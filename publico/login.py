
# --------------------------------------------------------------------
# Login do profissional
# --------------------------------------------------------------------

from flask import (
    Blueprint,
    render_template,
    request,
    session,
    redirect,
    url_for,
    current_app
)

from werkzeug.security import check_password_hash

from privado.includes.funcoes import executar, check_session
from privado.includes.validacoes import validar_login

login = Blueprint("login", __name__)


@login.route("/login", methods=["GET", "POST"])
def entrar():

    # Se já tem sessão, vai diretamente para o dashboard.
    if check_session():
        return redirect(url_for("home.inicio"))

    erros = []
    email = ""

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        erros = validar_login(email, password)

        if not erros:

            try:

                linhas = executar(
                    """
                    SELECT id, nome, email, password
                    FROM profissionais
                    WHERE email = %s
                    LIMIT 1
                    """,
                    (email,),
                    fetch=True
                )

                utilizador = linhas[0] if linhas else None

                if (
                    utilizador
                    and check_password_hash(
                        utilizador["password"],
                        password
                    )
                ):

                    session.clear()

                    session.permanent = True

                    session["profissional_id"] = utilizador["id"]
                    session["codigo_profissional"] = (
                        f"PROF-{utilizador['id']:06d}"
                    )
                    session["nome"] = utilizador["nome"]
                    session["email"] = utilizador["email"]

                    return redirect(
                        url_for("home.inicio")
                    )

                erros.append(
                    "E-mail ou palavra-passe incorretos."
                )

            except Exception as err:

                # A falha da base de dados afeta o login,
                # não a página pública.
                current_app.logger.exception(
                    "Erro no login: %s",
                    err
                )

                erros.append(
                    "Não foi possível validar o acesso porque "
                    "o serviço de dados está temporariamente "
                    "indisponível. Tente novamente mais tarde."
                )

    return render_template(
        "publico/login.html",
        erros=erros,
        email=email
    )
