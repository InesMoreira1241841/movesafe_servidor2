
# --------------------------------------------------------------------
# Módulo Doentes: lista, novo, ficha, editar, arquivar e desarquivar.
# Cada profissional só pode consultar e gerir os seus próprios doentes.
# --------------------------------------------------------------------

from flask import (
    Blueprint, render_template, request, redirect, url_for,
    flash, abort, session
)

from privado.includes.funcoes import executar, exigir_login
from privado.includes.validacoes import validar_doente

doentes = Blueprint("doentes", __name__)


def _ler_formulario():
    return {
        "codigo_clinico": request.form.get("codigo_clinico", "").strip().upper(),
        "idade": request.form.get("idade", "").strip(),
        "patologia": request.form.get("patologia", "").strip(),
        "protocolo": request.form.get("protocolo", "").strip(),
    }


def _buscar_doente(doente_id):
    """Devolve o doente apenas se pertencer ao profissional autenticado."""
    linhas = executar(
        """
        SELECT d.*,
               'DOEN-' || LPAD(
                   d.id::text,
                   GREATEST(6, LENGTH(d.id::text)),
                   '0'
               ) AS codigo_interno
        FROM doentes d
        WHERE d.id = %s
          AND d.profissional_id = %s
        """,
        (doente_id, session.get("profissional_id")),
        fetch=True
    )

    if not linhas:
        # Não revelar se o ID existe mas pertence a outro profissional.
        abort(404)

    return linhas[0]


def _codigo_em_uso(codigo, ignorar_id=0):
    linhas = executar(
        """
        SELECT 1
        FROM doentes
        WHERE codigo_clinico = %s
          AND id <> %s
        LIMIT 1
        """,
        (codigo, ignorar_id),
        fetch=True
    )

    return bool(linhas)


@doentes.route("/doentes")
@exigir_login
def lista():
    arquivados = request.args.get("modo") == "arquivados"

    linhas = executar(
        """
        SELECT d.*,
               'DOEN-' || LPAD(
                   d.id::text,
                   GREATEST(6, LENGTH(d.id::text)),
                   '0'
               ) AS codigo_interno,
               (
                   SELECT COUNT(*)
                   FROM sessoes s
                   WHERE s.doente_id = d.id
               ) AS n_sessoes
        FROM doentes d
        WHERE d.profissional_id = %s
          AND d.arquivado = %s
        ORDER BY d.codigo_clinico
        """,
        (session.get("profissional_id"), arquivados),
        fetch=True
    )

    return render_template(
        "privado/doentes.html",
        doentes=linhas,
        arquivados=arquivados
    )


@doentes.route("/doentes/novo", methods=["GET", "POST"])
@exigir_login
def novo():
    erros = []

    dados = {
        "codigo_clinico": "",
        "idade": "",
        "patologia": "",
        "protocolo": ""
    }

    if request.method == "POST":
        dados = _ler_formulario()
        erros = validar_doente(dados)

        if not erros and _codigo_em_uso(dados["codigo_clinico"]):
            erros.append(
                "O código clínico '" + dados["codigo_clinico"] + "' já existe."
            )

        if not erros:
            linhas = executar(
                """
                INSERT INTO doentes
                    (
                        codigo_clinico,
                        idade,
                        patologia,
                        protocolo,
                        profissional_id
                    )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    dados["codigo_clinico"],
                    int(dados["idade"]),
                    dados["patologia"],
                    dados["protocolo"],
                    session.get("profissional_id")
                ),
                fetch=True
            )

            flash("Doente registado com sucesso.", "ok")

            return redirect(
                url_for("doentes.ficha", doente_id=linhas[0]["id"])
            )

    return render_template(
        "privado/doente_form.html",
        dados=dados,
        erros=erros,
        editar=False
    )


@doentes.route("/doentes/<int:doente_id>")
@exigir_login
def ficha(doente_id):
    doente = _buscar_doente(doente_id)

    sessoes = executar(
        """
        SELECT
            s.id,
            s.data,
            s.hora_inicio,
            s.duracao_min,
            s.profissional,
            s.estado,
            COUNT(r.id) AS n_registos,
            ROUND(AVG(r.fc)::numeric, 1) AS fc_media,
            ROUND(AVG(r.rmssd)::numeric, 1) AS rmssd_medio,
            ROUND(MAX(r.temperatura)::numeric, 1) AS temperatura_max,
            ROUND(MAX(r.fadiga_pct)::numeric, 1) AS fadiga_max,
            (
                SELECT COUNT(*)
                FROM alertas a
                WHERE a.sessao_id = s.id
            ) AS n_alertas,
            ROUND(
                100.0 * COUNT(r.id) FILTER (
                    WHERE r.zona = 'segura'
                ) / NULLIF(COUNT(r.id), 0),
                1
            ) AS pct_segura,
            ROUND(
                100.0 * COUNT(r.id) FILTER (
                    WHERE r.zona = 'limite'
                ) / NULLIF(COUNT(r.id), 0),
                1
            ) AS pct_limite,
            ROUND(
                100.0 * COUNT(r.id) FILTER (
                    WHERE r.zona = 'sobrecarga'
                ) / NULLIF(COUNT(r.id), 0),
                1
            ) AS pct_sobrecarga
        FROM sessoes s
        LEFT JOIN registos r ON r.sessao_id = s.id
        WHERE s.doente_id = %s
        GROUP BY s.id
        ORDER BY s.id DESC
        """,
        (doente_id,),
        fetch=True
    )

    ativa = next(
        (s for s in sessoes if s["estado"] == "ativa"),
        None
    )

    return render_template(
        "privado/doente_ficha.html",
        doente=doente,
        sessoes=sessoes,
        ativa=ativa
    )


@doentes.route("/doentes/<int:doente_id>/editar", methods=["GET", "POST"])
@exigir_login
def editar(doente_id):
    doente = _buscar_doente(doente_id)
    erros = []

    dados = {
        "codigo_clinico": doente["codigo_clinico"] or "",
        "idade": str(
            doente["idade"] if doente["idade"] is not None else ""
        ),
        "patologia": doente["patologia"] or "",
        "protocolo": doente["protocolo"] or "",
    }

    if request.method == "POST":
        dados = _ler_formulario()
        erros = validar_doente(dados)

        if not erros and _codigo_em_uso(
            dados["codigo_clinico"],
            doente_id
        ):
            erros.append(
                "O código clínico '" + dados["codigo_clinico"] + "' já existe."
            )

        if not erros:
            executar(
                """
                UPDATE doentes
                SET
                    codigo_clinico = %s,
                    idade = %s,
                    patologia = %s,
                    protocolo = %s
                WHERE id = %s
                  AND profissional_id = %s
                """,
                (
                    dados["codigo_clinico"],
                    int(dados["idade"]),
                    dados["patologia"],
                    dados["protocolo"],
                    doente_id,
                    session.get("profissional_id")
                )
            )

            flash("Doente atualizado com sucesso.", "ok")

            return redirect(
                url_for("doentes.ficha", doente_id=doente_id)
            )

    return render_template(
        "privado/doente_form.html",
        dados=dados,
        erros=erros,
        editar=True,
        doente_id=doente_id
    )


@doentes.route("/doentes/<int:doente_id>/arquivar", methods=["POST"])
@exigir_login
def arquivar(doente_id):
    _buscar_doente(doente_id)

    ativas = executar(
        """
        SELECT 1
        FROM sessoes s
        JOIN doentes d ON d.id = s.doente_id
        WHERE s.doente_id = %s
          AND d.profissional_id = %s
          AND s.estado = 'ativa'
        LIMIT 1
        """,
        (doente_id, session.get("profissional_id")),
        fetch=True
    )

    if ativas:
        flash(
            "Não é possível arquivar: o doente tem uma sessão em curso. "
            "Termina-a primeiro.",
            "erro"
        )

        return redirect(
            url_for("doentes.ficha", doente_id=doente_id)
        )

    executar(
        """
        UPDATE doentes
        SET arquivado = TRUE
        WHERE id = %s
          AND profissional_id = %s
        """,
        (doente_id, session.get("profissional_id"))
    )

    flash("Doente arquivado. O histórico foi mantido.", "ok")

    return redirect(url_for("doentes.lista"))


@doentes.route("/doentes/<int:doente_id>/desarquivar", methods=["POST"])
@exigir_login
def desarquivar(doente_id):
    _buscar_doente(doente_id)

    executar(
        """
        UPDATE doentes
        SET arquivado = FALSE
        WHERE id = %s
          AND profissional_id = %s
        """,
        (doente_id, session.get("profissional_id"))
    )

    flash("Doente restaurado.", "ok")

    return redirect(
        url_for("doentes.lista", modo="arquivados")
    )
