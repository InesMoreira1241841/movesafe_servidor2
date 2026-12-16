from flask import Blueprint, render_template, request, redirect, url_for, session

from privado.doentes import _buscar_doente
from privado.includes.funcoes import executar, exigir_login

historico = Blueprint("historico", __name__)


def _sessoes_do_doente(doente_id):
    linhas = executar(
        """
        SELECT s.id, s.data, s.hora_inicio, s.duracao_min, s.estado,
               COUNT(r.id) AS n_registos,
               ROUND(AVG(r.fc)::numeric, 1) AS fc_media,
               ROUND(AVG(r.rmssd)::numeric, 1) AS rmssd_medio,
               ROUND(MAX(r.temperatura)::numeric, 1) AS temperatura_max,
               ROUND(MAX(r.fadiga_pct)::numeric, 1) AS fadiga_max,
               (SELECT COUNT(*) FROM alertas a WHERE a.sessao_id = s.id) AS n_alertas,
               ROUND(100.0 * COUNT(r.id) FILTER (WHERE r.zona = 'segura') / NULLIF(COUNT(r.id), 0), 1) AS pct_segura,
               ROUND(100.0 * COUNT(r.id) FILTER (WHERE r.zona = 'limite') / NULLIF(COUNT(r.id), 0), 1) AS pct_limite,
               ROUND(100.0 * COUNT(r.id) FILTER (WHERE r.zona = 'sobrecarga') / NULLIF(COUNT(r.id), 0), 1) AS pct_sobrecarga
        FROM sessoes s
        JOIN doentes d ON d.id = s.doente_id
        LEFT JOIN registos r ON r.sessao_id = s.id
        WHERE s.doente_id = %s AND d.profissional_id = %s
        GROUP BY s.id
        ORDER BY s.id
        """,
        (doente_id, session.get("profissional_id")),
        fetch=True
    )

    resultado = []
    for linha in linhas:
        s = dict(linha)
        for k in (
            "fc_media", "rmssd_medio", "temperatura_max", "fadiga_max",
            "pct_segura", "pct_limite", "pct_sobrecarga"
        ):
            s[k] = float(s[k]) if s[k] is not None else None
        resultado.append(s)

    return resultado


@historico.route("/historico")
@exigir_login
def escolher():
    doentes = executar(
        """
        SELECT id, codigo_clinico
        FROM doentes
        WHERE profissional_id = %s
        ORDER BY codigo_clinico
        """,
        (session.get("profissional_id"),),
        fetch=True
    )

    doente_id = request.args.get("doente_id", type=int)
    doente = None
    sessoes = []

    if doente_id is not None:
        # A validação impede consultar o histórico de outro profissional.
        doente = _buscar_doente(doente_id)
        sessoes = _sessoes_do_doente(doente_id)

    return render_template(
        "privado/historico.html",
        doentes=doentes,
        doente=doente,
        sessoes=sessoes
    )


@historico.route("/doentes/<int:doente_id>/historico")
@exigir_login
def ver(doente_id):
    _buscar_doente(doente_id)
    return redirect(
        url_for("historico.escolher", doente_id=doente_id)
    )
