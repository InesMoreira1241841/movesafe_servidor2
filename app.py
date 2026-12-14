# --------------------------------------------------------------------
# MoveSafe - Servidor 2 (ponto de entrada)
# Cria a aplicação, liga as pastas e regista as rotas.
# --------------------------------------------------------------------
import os
from datetime import timedelta

from flask import Flask

from config.config import APP_NAME, APP_VERSION, APP_COPYRIGHT, DATABASE_URL, SECRET_KEY
from privado.includes.funcoes import iniciar_bd
from privado.home import home
from privado.doentes import doentes
from privado.sessoes import sessoes
from privado.api import api
from publico.index import index
from publico.login import login
from publico.logout import logout
from privado.historico import historico

# template_folder="." -> os HTML são pedidos com o caminho a partir da raiz
#                        (ex.: "publico/login.html", "assets/includes/head.html")
# static_folder="assets" -> CSS, JS e imagens ficam em /assets/css/..., /assets/js/..., /assets/img/...
app = Flask(__name__, template_folder=".", static_folder="assets", static_url_path="/assets")

app.config.update(
    SECRET_KEY=SECRET_KEY,
    SESSION_COOKIE_HTTPONLY=True,                          # o JavaScript não consegue ler o cookie
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=bool(os.environ.get("VERCEL")),  # só HTTPS quando está online
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),         # um turno de trabalho
)

app.register_blueprint(index)
app.register_blueprint(login)
app.register_blueprint(logout)
app.register_blueprint(home)
app.register_blueprint(doentes)
app.register_blueprint(sessoes)
app.register_blueprint(api)
app.register_blueprint(historico)


@app.context_processor
def variaveis_globais():
    # Disponíveis em todos os HTML, como as constantes do config.php
    return dict(APP_NAME=APP_NAME, APP_VERSION=APP_VERSION, APP_COPYRIGHT=APP_COPYRIGHT)


_bd_pronta = False


@app.before_request
def garantir_bd():
    # Cria as tabelas na primeira chamada (só se já houver base de dados ligada)
    global _bd_pronta
    if not _bd_pronta and DATABASE_URL:
        iniciar_bd()
        _bd_pronta = True


if __name__ == "__main__":
    app.run(debug=True)
