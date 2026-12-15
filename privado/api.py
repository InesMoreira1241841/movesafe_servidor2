# --------------------------------------------------------------------
# Rotas da API (equivalente aos processa_*.php / *_ajax.php do LusoHealth)
#   POST /api/dados            <- Servidor 1 (Pessoa 2); protegido pela chave X-API-Key
#   GET  /api/ultimos/<sessao> -> dashboard; protegido pelo login do profissional
#   GET  /saude                -> verificação rápida do estado
# --------------------------------------------------------------------
from flask import Blueprint, request, jsonify

from config.config import CHAVE, DATABASE_URL
from privado.includes.funcoes import executar, exigir_login_api
from privado.includes.validacoes import validar_pacote

api = Blueprint("api", __name__)


@api.route("/saude")
def saude():
    return jsonify(estado="online", base_de_dados=bool(DATABASE_URL))


@api.route("/api/dados", methods=["POST"])
def receber():
    if request.headers.get("X-API-Key") != CHAVE:
        return jsonify(erro="não autorizado"), 401

    d = request.get_json(silent=True)

    erros = validar_pacote(d)
    if erros:
        return jsonify(erros=erros), 400

    sessao = executar("SELECT estado FROM sessoes WHERE id=%s", (d["sessao_id"],), fetch=True)
    if not sessao:
        return jsonify(erro="sessão inexistente"), 404
    if sessao[0]["estado"] != "ativa":
        return jsonify(erro="sessão terminada"), 409

    executar(
        "INSERT INTO registos (sessao_id, timestamp, temperatura, fc, rmssd, "
        "emg_rms, fadiga_pct, zona, alerta_ativo) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (d["sessao_id"], d["timestamp"], d["temperatura"], d["fc"], d["rmssd"],
         d["emg_rms"], d["fadiga_pct"], d["zona"], bool(d["alerta_ativo"])))
    return jsonify(ok=True), 201


@api.route("/api/ultimos/<int:sessao_id>")
@exigir_login_api
def ultimos(sessao_id):
    linhas = executar(
        "SELECT * FROM registos WHERE sessao_id=%s ORDER BY id DESC LIMIT 60",
        (sessao_id,), fetch=True)
    return jsonify(linhas[::-1])


@api.route("/api/sessao/<int:sessao_id>/registos")
@exigir_login_api
def todos_registos(sessao_id):
    """Devolve todos os registos de uma sessão, por ordem cronológica."""
    existe = executar("SELECT id FROM sessoes WHERE id = %s", (sessao_id,), fetch=True)
    if not existe:
        return jsonify(erro="sessão inexistente"), 404
    linhas = executar(
        "SELECT * FROM registos WHERE sessao_id = %s ORDER BY id ASC",
        (sessao_id,), fetch=True)
    return jsonify(linhas)
