# Terminar sessão através de POST.
from flask import Blueprint, session, redirect, url_for
from privado.includes.funcoes import exigir_login

logout = Blueprint("logout", __name__)


@logout.route("/logout", methods=["POST"])
@exigir_login
def sair():
    session.clear()
    return redirect(url_for("login.entrar"))
