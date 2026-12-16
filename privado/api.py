# API do Servidor 2: ingestão, consulta e eventos de alerta.
import logging
import hmac
from datetime import datetime, timezone

import psycopg2
import psycopg2.extras
from flask import Blueprint, request, jsonify, session

from config.config import CHAVE, DATABASE_URL
from privado.includes.funcoes import executar, exigir_login_api
from privado.includes.validacoes import validar_pacote

api = Blueprint("api", __name__)
logger = logging.getLogger(__name__)


def _sessao_do_profissional(sessao_id):
    """Confirma que a sessão pertence a um doente do profissional autenticado."""
    return executar(
        """
        SELECT s.id
        FROM sessoes s
        JOIN doentes d ON d.id = s.doente_id
        WHERE s.id = %s AND d.profissional_id = %s
        """,
        (sessao_id, session.get("profissional_id")),
        fetch=True
    )


@api.route("/saude")
def saude():
    if not DATABASE_URL:
        return jsonify(estado="degradado", base_de_dados=False), 503

    try:
        with psycopg2.connect(DATABASE_URL) as con:
            with con.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()

        return jsonify(estado="online", base_de_dados=True), 200

    except psycopg2.Error as erro:
        logger.exception(
            "Falha na verificação de ligação à base de dados: %s",
            erro
        )
        return jsonify(estado="degradado", base_de_dados=False), 503


@api.route("/api/dados", methods=["POST"])
def receber():
    # Autenticação máquina-a-máquina através da chave configurada.
    # Nota: esta chave ainda é global; a associação individual do dispositivo
    # à sessão será tratada numa etapa posterior.
    chave_recebida = request.headers.get("X-API-Key", "")
    if not CHAVE or not hmac.compare_digest(chave_recebida, CHAVE):
        return jsonify(erro="não autorizado"), 401

    if not request.is_json:
        return jsonify(erro="Content-Type tem de ser application/json"), 400

    dados = request.get_json(silent=True)
    erros = validar_pacote(dados)
    if erros:
        return jsonify(erros=erros), 400

    if not DATABASE_URL:
        return jsonify(erro="base de dados não configurada"), 503

    instante = datetime.fromisoformat(
        dados["timestamp"].replace("Z", "+00:00")
    )
    if instante.tzinfo is None:
        instante = instante.replace(tzinfo=timezone.utc)

    timestamp_db = (
        instante.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z")
    )

    try:
        con = psycopg2.connect(DATABASE_URL)
        try:
            with con:
                with con.cursor(
                    cursor_factory=psycopg2.extras.RealDictCursor
                ) as cur:
                    cur.execute(
                        "SELECT estado FROM sessoes WHERE id = %s FOR UPDATE",
                        (dados["sessao_id"],)
                    )
                    sessao = cur.fetchone()

                    if not sessao:
                        return jsonify(erro="sessão inexistente"), 404

                    if sessao["estado"] != "ativa":
                        return jsonify(erro="sessão terminada"), 409

                    cur.execute(
                        """
                        SELECT alerta_ativo
                        FROM registos
                        WHERE sessao_id = %s
                        ORDER BY id DESC
                        LIMIT 1
                        """,
                        (dados["sessao_id"],)
                    )
                    anterior = cur.fetchone()

                    cur.execute(
                        """
                        INSERT INTO registos
                            (sessao_id, timestamp, temperatura, fc, rmssd,
                             emg_rms, fadiga_pct, zona, alerta_ativo)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        RETURNING id
                        """,
                        (
                            dados["sessao_id"],
                            timestamp_db,
                            dados["temperatura"],
                            dados["fc"],
                            dados["rmssd"],
                            dados["emg_rms"],
                            dados["fadiga_pct"],
                            dados["zona"],
                            dados["alerta_ativo"]
                        )
                    )
                    registo_id = cur.fetchone()["id"]

                    if dados["alerta_ativo"] and (
                        not anterior or not anterior["alerta_ativo"]
                    ):
                        cur.execute(
                            """
                            INSERT INTO alertas
                                (sessao_id, registo_id, timestamp, tipo, mensagem)
                            VALUES (%s, %s, %s, %s, %s)
                            """,
                            (
                                dados["sessao_id"],
                                registo_id,
                                timestamp_db,
                                "sobrecarga",
                                "Foi recebido um novo evento de alerta de sobrecarga."
                            )
                        )
        finally:
            con.close()

        return jsonify(ok=True, registo_id=registo_id), 201

    except psycopg2.Error:
        return jsonify(erro="falha ao guardar o registo"), 500


@api.route("/api/ultimos/<int:sessao_id>")
@exigir_login_api
def ultimos(sessao_id):
    if not _sessao_do_profissional(sessao_id):
        return jsonify(erro="sessão inexistente"), 404

    linhas = executar(
        """
        SELECT *
        FROM (
            SELECT * FROM registos
            WHERE sessao_id = %s
            ORDER BY id DESC
            LIMIT 60
        ) r
        ORDER BY id ASC
        """,
        (sessao_id,),
        fetch=True
    )
    return jsonify(linhas)


@api.route("/api/sessao/<int:sessao_id>/registos")
@exigir_login_api
def todos_registos(sessao_id):
    if not _sessao_do_profissional(sessao_id):
        return jsonify(erro="sessão inexistente"), 404

    limite = min(max(request.args.get("limit", 5000, type=int), 1), 5000)
    antes_id = request.args.get("before_id", type=int)

    if antes_id:
        linhas = executar(
            """
            SELECT *
            FROM (
                SELECT * FROM registos
                WHERE sessao_id = %s AND id < %s
                ORDER BY id DESC
                LIMIT %s
            ) r
            ORDER BY id ASC
            """,
            (sessao_id, antes_id, limite),
            fetch=True
        )
    else:
        linhas = executar(
            """
            SELECT *
            FROM (
                SELECT * FROM registos
                WHERE sessao_id = %s
                ORDER BY id DESC
                LIMIT %s
            ) r
            ORDER BY id ASC
            """,
            (sessao_id, limite),
            fetch=True
        )

    return jsonify(linhas)


@api.route("/api/sessao/<int:sessao_id>/alertas")
@exigir_login_api
def alertas_sessao(sessao_id):
    if not _sessao_do_profissional(sessao_id):
        return jsonify(erro="sessão inexistente"), 404

    linhas = executar(
        """
        SELECT id, timestamp, tipo, mensagem
        FROM alertas
        WHERE sessao_id = %s
        ORDER BY id DESC
        LIMIT 50
        """,
        (sessao_id,),
        fetch=True
    )
    return jsonify(linhas)
