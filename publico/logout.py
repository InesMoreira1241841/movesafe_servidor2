# --------------------------------------------------------------------
# Terminar sessão (equivalente ao public/logout.php)
# --------------------------------------------------------------------
from flask import Blueprint, session, redirect, url_for

logout = Blueprint("logout", __name__)


@logout.route("/logout")
def sair():
    session.clear()
    return redirect(url_for("login.entrar"))
