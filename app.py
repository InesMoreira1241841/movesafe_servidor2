# --------------------------------------------------------------------
# MoveSafe - Servidor 2 (ponto de entrada)
# Cria a aplicação, liga as pastas e regista as rotas.
# --------------------------------------------------------------------
import os
import hmac
import secrets
from datetime import timedelta

from flask import Flask, request, session, abort

from config.config import APP_NAME, APP_VERSION, APP_COPYRIGHT, DATABASE_URL, SECRET_KEY, IS_PRODUCTION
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
    SESSION_COOKIE_SECURE=IS_PRODUCTION,  # só HTTPS quando está online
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


@app.context_processor
def inject_csrf_token():
    def csrf_token():
        token = session.get("_csrf_token")
        if not token:
            token = secrets.token_urlsafe(32)
            session["_csrf_token"] = token
        return token
    return {"csrf_token": csrf_token}


@app.before_request
def proteger_post_csrf():
    # A ingestão servidor-a-servidor usa X-API-Key; as restantes operações POST
    # dependem da sessão do browser e exigem token CSRF.
    if request.method == "POST" and request.path != "/api/dados":
        esperado = session.get("_csrf_token", "")
        recebido = request.form.get("_csrf_token", "") or request.headers.get("X-CSRF-Token", "")
        if not esperado or not recebido or not hmac.compare_digest(esperado, recebido):
            abort(400, description="Token CSRF inválido ou em falta.")


# Inicialização explícita apenas no arranque local. Em produção, aplicar
# migrations SQL como etapa de deploy, não durante uma requisição HTTP.
if __name__ == "__main__":
    if DATABASE_URL:
        iniciar_bd()
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", use_reloader=False)
