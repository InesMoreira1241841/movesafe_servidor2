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
    erros = []

    if not dados:
        return ["JSON inválido."]

    em_falta = [c for c in CAMPOS if c not in dados]
    if em_falta:
        erros.append("Campos em falta: " + ", ".join(em_falta) + ".")
        return erros

    if not isinstance(dados["sessao_id"], int) or isinstance(dados["sessao_id"], bool):
        erros.append("sessao_id tem de ser um número inteiro.")

    if dados["zona"] not in ZONAS:
        erros.append("Zona inválida (usar: segura, limite ou sobrecarga).")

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
