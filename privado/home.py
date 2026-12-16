# --------------------------------------------------------------------
# Dashboard: encaminha para uma sessão ativa pertencente ao profissional.
# --------------------------------------------------------------------
from flask import (
    Blueprint, redirect, url_for, flash,
    current_app, abort, session
)

from privado.includes.funcoes import executar, exigir_login

home = Blueprint("home", __name__)


@home.route("/dashboard")
@exigir_login
def inicio():
    try:
        ativas = executar(
            """
            SELECT s.id
            FROM sessoes s
            JOIN doentes d ON d.id = s.doente_id
            WHERE s.estado = 'ativa'
              AND d.profissional_id = %s
            ORDER BY s.id DESC
            LIMIT 1
            """,
            (session.get("profissional_id"),),
            fetch=True
        )
    except Exception as err:
        current_app.logger.exception(
            "Não foi possível carregar o dashboard: %s",
            err
        )
        abort(
            503,
            description=(
                "A área clínica está temporariamente indisponível "
                "porque não foi possível ligar à base de dados."
            )
        )

    if ativas:
        return redirect(
            url_for("sessoes.ver", sessao_id=ativas[0]["id"])
        )

    flash(
        "Não há nenhuma sessão de reabilitação em curso. "
        "Escolhe um doente e inicia uma nova sessão.",
        "info"
    )
    return redirect(url_for("doentes.lista"))
