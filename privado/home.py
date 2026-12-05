# --------------------------------------------------------------------
# Página inicial da área clínica = Dashboard (equivalente ao home.php)
# SEGURANÇA: só acessível com o login feito.
# --------------------------------------------------------------------
from flask import Blueprint, render_template

from privado.includes.funcoes import exigir_login

home = Blueprint("home", __name__)


@home.route("/dashboard")
@exigir_login
def inicio():
    # Por agora a sessão é fixa; mais tarde vem da escolha do doente/sessão
    return render_template("privado/home.html", sessao_id=1)
