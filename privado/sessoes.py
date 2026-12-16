# --------------------------------------------------------------------
# Sessões de reabilitação: iniciar, ver (dashboard) e terminar.
# O acesso a cada sessão é limitado ao profissional proprietário do doente.
# --------------------------------------------------------------------
from datetime import datetime
from zoneinfo import ZoneInfo

import psycopg2
from flask import (
    Blueprint, render_template, redirect, url_for,
    flash, abort, session
)

from privado.doentes import _buscar_doente
from privado.includes.funcoes import executar, exigir_login

sessoes = Blueprint("sessoes", __name__)

FUSO = ZoneInfo("Europe/Lisbon")


def _agora():
    return datetime.now(FUSO)


def _buscar_sessao(sessao_id):
    linhas = executar(
        """
        SELECT s.*, d.codigo_clinico
        FROM sessoes s
        JOIN doentes d ON d.id = s.doente_id
        WHERE s.id = %s AND d.profissional_id = %s
        """,
        (sessao_id, session.get("profissional_id")),
        fetch=True
    )
    if not linhas:
        abort(404)
    return linhas[0]


@sessoes.route("/doentes/<int:doente_id>/sessoes/nova", methods=["POST"])
@exigir_login
def nova(doente_id):
    doente = _buscar_doente(doente_id)

    if doente["arquivado"]:
        flash(
            "Este doente está arquivado. Restaura-o antes de iniciar uma sessão.",
            "erro"
        )
        return redirect(url_for("doentes.ficha", doente_id=doente_id))

    ativas = executar(
        """
        SELECT id FROM sessoes
        WHERE doente_id = %s AND estado = 'ativa'
        LIMIT 1
        """,
        (doente_id,),
        fetch=True
    )

    if ativas:
        flash(
            "Este doente já tem a sessão nº " + str(ativas[0]["id"]) + " em curso.",
            "erro"
        )
        return redirect(
            url_for("sessoes.ver", sessao_id=ativas[0]["id"])
        )

    agora = _agora()

    try:
        linhas = executar(
            """
            INSERT INTO sessoes
                (doente_id, data, hora_inicio, duracao_min, profissional, estado)
            VALUES (%s, %s, %s, 0, %s, 'ativa')
            RETURNING id
            """,
            (
                doente_id,
                agora.strftime("%Y-%m-%d"),
                agora.strftime("%H:%M:%S"),
                session.get("nome", "")
            ),
            fetch=True
        )
    except psycopg2.IntegrityError:
        # O índice único impede duas sessões ativas para o mesmo doente.
        flash("Este doente já tem uma sessão em curso.", "erro")
        return redirect(url_for("doentes.ficha", doente_id=doente_id))

    flash("Sessão de reabilitação iniciada.", "ok")
    return redirect(
        url_for("sessoes.ver", sessao_id=linhas[0]["id"])
    )


@sessoes.route("/sessoes/<int:sessao_id>")
@exigir_login
def ver(sessao_id):
    sessao = _buscar_sessao(sessao_id)
    return render_template("privado/home.html", sessao=sessao)


@sessoes.route("/sessoes/<int:sessao_id>/terminar", methods=["POST"])
@exigir_login
def terminar(sessao_id):
    sessao = _buscar_sessao(sessao_id)

    if sessao["estado"] != "ativa":
        flash("Esta sessão já estava terminada.", "info")
        return redirect(
            url_for("doentes.ficha", doente_id=sessao["doente_id"])
        )

    fim = _agora()
    inicio = datetime.strptime(
        sessao["data"] + " " + sessao["hora_inicio"],
        "%Y-%m-%d %H:%M:%S"
    ).replace(tzinfo=FUSO)

    minutos = max(0, int((fim - inicio).total_seconds() // 60))

    executar(
        """
        UPDATE sessoes
        SET estado = 'terminada', hora_fim = %s, duracao_min = %s
        WHERE id = %s AND estado = 'ativa'
        """,
        (fim.strftime("%H:%M:%S"), minutos, sessao_id)
    )

    flash("Sessão de reabilitação terminada.", "ok")
    return redirect(
        url_for("doentes.ficha", doente_id=sessao["doente_id"])
    )
