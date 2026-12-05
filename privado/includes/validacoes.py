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

    if dados["zona"] not in ZONAS:
        erros.append("Zona inválida (usar: segura, limite ou sobrecarga).")

    return erros
