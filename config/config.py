
# Configuração central do MoveSafe.
# A aplicação pública não deve falhar só porque faltam credenciais
# administrativas ou porque a base de dados está indisponível.

import os
import secrets

APP_NAME = "MoveSafe"
APP_VERSION = "1.1.0"
APP_COPYRIGHT = "Copyright 2026 ©"

DATABASE_URL = os.environ.get("DATABASE_URL")
IS_PRODUCTION = (
    os.environ.get("FLASK_ENV") == "production"
    or bool(os.environ.get("VERCEL"))
)

# A chave da API só é necessária para receber dados do Servidor 1.
# Sem ela, o endpoint /api/dados rejeita os pedidos, mas o site público
# continua disponível.
CHAVE = os.environ.get("MOVESAFE_KEY")

# Necessária para sessões e CSRF.
# Em produção, definir sempre SECRET_KEY no ambiente para manter
# sessões estáveis entre instâncias.
SECRET_KEY = (
    os.environ.get("SECRET_KEY")
    or secrets.token_urlsafe(48)
)

# Nunca usar credenciais de teste como fallback em produção.
# A criação automática do primeiro profissional só ocorre
# se estas variáveis existirem.
if IS_PRODUCTION:
    ADMIN_NOME = os.environ.get("MOVESAFE_ADMIN_NOME")
    ADMIN_EMAIL = os.environ.get("MOVESAFE_ADMIN_EMAIL")
    ADMIN_PASSWORD = os.environ.get("MOVESAFE_ADMIN_PASSWORD")
else:
    ADMIN_NOME = os.environ.get(
        "MOVESAFE_ADMIN_NOME", "Profissional Teste"
    )
    ADMIN_EMAIL = os.environ.get(
        "MOVESAFE_ADMIN_EMAIL", "teste@movesafe.pt"
    )
    ADMIN_PASSWORD = os.environ.get(
        "MOVESAFE_ADMIN_PASSWORD", "123456"
    )

ZONAS = {"segura", "limite", "sobrecarga"}

CAMPOS = [
    "sessao_id",
    "timestamp",
    "temperatura",
    "fc",
    "rmssd",
    "emg_rms",
    "fadiga_pct",
    "zona",
    "alerta_ativo"
]
