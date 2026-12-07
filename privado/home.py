# --------------------------------------------------------------------
# Dashboard (equivalente ao home.php)
# O dashboard de uma sessão está em privado/sessoes.py (/sessoes/<id>).
# Esta rota leva à sessão que estiver em curso.
# SEGURANÇA: só acessível com o login feito.
# --------------------------------------------------------------------
from flask import Blueprint, redirect, url_for, flash

from privado.includes.funcoes import executar, exigir_login

home = Blueprint("home", __name__)


@home.route("/dashboard")
@exigir_login
def inicio():
    ativas = executar(
        "SELECT id FROM sessoes WHERE estado = 'ativa' ORDER BY id DESC LIMIT 1", fetch=True)

    if ativas:
        return redirect(url_for("sessoes.ver", sessao_id=ativas[0]["id"]))

    flash("Não há nenhuma sessão de reabilitação em curso. "
          "Escolhe um doente e inicia uma nova sessão.", "info")
    return redirect(url_for("doentes.lista"))
