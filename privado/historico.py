from flask import Blueprint, render_template

from privado.doentes import _buscar_doente
from privado.includes.funcoes import executar, exigir_login

historico = Blueprint("historico", __name__)


@historico.route("/doentes/<int:doente_id>/historico")
@exigir_login
def ver(doente_id):
    doente = _buscar_doente(doente_id)
    linhas = executar(
        """
        SELECT s.id, s.data, s.hora_inicio, s.duracao_min, s.estado,
               COUNT(r.id) AS n_registos,
               ROUND(AVG(r.temperatura)::numeric, 1) AS temp_media,
               ROUND(AVG(r.fc)::numeric, 0) AS fc_media,
               ROUND(AVG(r.rmssd)::numeric, 1) AS rmssd_medio,
               ROUND(MAX(r.fadiga_pct)::numeric, 1) AS fadiga_max,
               COUNT(*) FILTER (WHERE r.alerta_ativo) AS n_alertas,
               COUNT(*) FILTER (WHERE r.zona = 'segura') AS n_segura,
               COUNT(*) FILTER (WHERE r.zona = 'limite') AS n_limite,
               COUNT(*) FILTER (WHERE r.zona = 'sobrecarga') AS n_sobrecarga
        FROM sessoes s
        LEFT JOIN registos r ON r.sessao_id = s.id
        WHERE s.doente_id = %s
        GROUP BY s.id
        ORDER BY s.id
        """,
        (doente_id,), fetch=True)

    sessoes = []
    for linha in linhas:
        s = dict(linha)
        for k in ("temp_media", "fc_media", "rmssd_medio", "fadiga_max"):
            s[k] = float(s[k]) if s[k] is not None else None
        sessoes.append(s)

    return render_template("privado/historico.html", doente=doente, sessoes=sessoes)