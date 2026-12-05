# --------------------------------------------------------------------
# Site introdutório (equivalente ao public/index.php)
# --------------------------------------------------------------------
from flask import Blueprint, render_template

index = Blueprint("index", __name__)


@index.route("/")
def inicio():
    return render_template("publico/index.html")
