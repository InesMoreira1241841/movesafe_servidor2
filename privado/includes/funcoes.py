
# --------------------------------------------------------------------
# Funções reutilizáveis (equivalente ao funcoes.php)
# --------------------------------------------------------------------

import os
from functools import wraps

import psycopg2
import psycopg2.extras

from flask import session, redirect, url_for, jsonify
from werkzeug.security import generate_password_hash

from config.config import (
    DATABASE_URL,
    ADMIN_NOME,
    ADMIN_EMAIL,
    ADMIN_PASSWORD
)

# Raiz do projeto (3 níveis acima deste ficheiro:
# includes -> privado -> raiz)
RAIZ = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)


# ------------------------------ BASE DE DADOS ------------------------------

def executar(sql, params=(), fetch=False):
    """
    Abre uma ligação à base de dados, executa a query e fecha.
    Devolve linhas se fetch=True.
    """

    if not DATABASE_URL:
        raise RuntimeError(
            "A base de dados não está configurada "
            "(DATABASE_URL em falta)."
        )

    con = psycopg2.connect(DATABASE_URL)

    try:
        with con.cursor(
            cursor_factory=psycopg2.extras.RealDictCursor
        ) as cur:

            cur.execute(sql, params)

            resultado = cur.fetchall() if fetch else None

        con.commit()

        return resultado

    finally:
        con.close()


def ler_sql(caminho_relativo):
    """Lê um ficheiro .sql."""

    caminho = os.path.join(RAIZ, caminho_relativo)

    with open(caminho, encoding="utf-8") as f:
        return f.read()


def iniciar_bd():
    """
    Inicializa o esquema e cria dados iniciais
    quando existem credenciais configuradas.
    """

    if not DATABASE_URL:
        raise RuntimeError(
            "Não é possível inicializar a base de dados: "
            "DATABASE_URL em falta."
        )

    executar(ler_sql("database/movesafe.sql"))

    n_prof = executar(
        "SELECT COUNT(*) AS n FROM profissionais",
        fetch=True
    )[0]["n"]

    if n_prof == 0 and ADMIN_NOME and ADMIN_EMAIL and ADMIN_PASSWORD:

        executar(
            """
            INSERT INTO profissionais (nome, email, password)
            VALUES (%s, %s, %s)
            """,
            (
                ADMIN_NOME,
                ADMIN_EMAIL.lower(),
                generate_password_hash(
                    ADMIN_PASSWORD,
                    method="pbkdf2:sha256"
                )
            )
        )

    n_doentes = executar(
        "SELECT COUNT(*) AS n FROM doentes",
        fetch=True
    )[0]["n"]

    if n_doentes == 0:
        executar(
            ler_sql("database/listas/doentes.sql")
        )


# ------------------------------ SESSÃO / LOGIN ------------------------------

def check_session():
    """Verifica se existe um profissional com sessão iniciada."""

    return "profissional_id" in session


def exigir_login(f):
    """
    Para páginas:
    sem sessão iniciada, redireciona para o login.
    """

    @wraps(f)
    def embrulho(*args, **kwargs):

        if not check_session():
            return redirect(url_for("login.entrar"))

        return f(*args, **kwargs)

    return embrulho


def exigir_login_api(f):
    """
    Para a API utilizada pelo dashboard:
    sem sessão iniciada, devolve 401 em vez de redirecionar.
    """

    @wraps(f)
    def embrulho(*args, **kwargs):

        if not check_session():
            return jsonify(erro="sessão expirada"), 401

        return f(*args, **kwargs)

    return embrulho
