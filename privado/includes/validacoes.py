# --------------------------------------------------------------------
# Validações (equivalente ao validacoes.php)
# Cada função devolve uma lista de erros (vazia se estiver tudo bem)
# --------------------------------------------------------------------
import re

from config.config import CAMPOS, ZONAS


# ------------------------------ LOGIN ------------------------------

def validar_login(email, password):
    erros = []

    if not email or len(email) > 100 or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        erros.append("Introduza um e-mail válido.")
    if len(password) < 6 or len(password) > 255:
        erros.append("A palavra-passe deve ter entre 6 e 255 caracteres.")

    return erros


# ------------------------------ PACOTES DO SERVIDOR 1 ------------------------------

def validar_pacote(dados):
    """Valida estrutura/tipos e limites técnicos de transporte (não clínicos)."""
    from datetime import datetime
    import math

    if not isinstance(dados, dict):
        return ["O corpo tem de ser um objeto JSON."]

    erros = []
    em_falta = [c for c in CAMPOS if c not in dados]
    if em_falta:
        return ["Campos em falta: " + ", ".join(em_falta) + "."]

    sid = dados["sessao_id"]
    if not isinstance(sid, int) or isinstance(sid, bool) or sid <= 0:
        erros.append("sessao_id tem de ser um inteiro positivo.")

    zona = dados["zona"]
    if not isinstance(zona, str) or zona not in ZONAS:
        erros.append("Zona inválida (usar: segura, limite ou sobrecarga).")

    if not isinstance(dados["alerta_ativo"], bool):
        erros.append("alerta_ativo tem de ser booleano (true/false).")
    if not isinstance(dados["fc"], int) or isinstance(dados["fc"], bool):
        erros.append("fc tem de ser um número inteiro.")

    limites = {
        "temperatura": (20.0, 50.0),  # limites técnicos muito amplos, não limiares clínicos
        "fc": (20.0, 250.0),
        "rmssd": (0.0, 500.0),
        "emg_rms": (0.0, 100000.0),
        "fadiga_pct": (0.0, 100.0),
    }
    for campo, (minimo, maximo) in limites.items():
        valor = dados[campo]
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            erros.append(f"{campo} tem de ser numérico.")
            continue
        if not math.isfinite(float(valor)) or not minimo <= float(valor) <= maximo:
            erros.append(f"{campo} está fora dos limites técnicos aceites ({minimo:g}–{maximo:g}).")

    timestamp = dados["timestamp"]
    if not isinstance(timestamp, str) or len(timestamp) > 40:
        erros.append("timestamp tem de ser uma string ISO 8601 válida.")
    else:
        try:
            datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError:
            erros.append("timestamp tem de respeitar o formato ISO 8601.")

    return erros


# ------------------------------ DOENTES ------------------------------

def validar_doente(d):
    """d = dicionário com codigo_clinico, idade, patologia, protocolo (texto)."""
    erros = []

    if not re.match(r"^[A-Z0-9\-]{3,30}$", d["codigo_clinico"]):
        erros.append("O código clínico deve ter entre 3 e 30 caracteres (letras, números e hífens).")

    if not d["idade"].isdigit() or not 0 <= int(d["idade"]) <= 120:
        erros.append("A idade deve ser um número entre 0 e 120.")

    if not d["patologia"] or len(d["patologia"]) > 150:
        erros.append("A patologia é obrigatória (máximo 150 caracteres).")

    if not d["protocolo"] or len(d["protocolo"]) > 200:
        erros.append("O protocolo de reabilitação é obrigatório (máximo 200 caracteres).")

    return erros
