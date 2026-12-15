# Configuração central do MoveSafe. Segredos de produção são obrigatórios.
import os
import secrets

APP_NAME = "MoveSafe"
APP_VERSION = "1.1.0"
APP_COPYRIGHT = "Copyright 2026 ©"

DATABASE_URL = os.environ.get("DATABASE_URL")
IS_PRODUCTION = os.environ.get("FLASK_ENV") == "production" or bool(os.environ.get("VERCEL"))

if IS_PRODUCTION:
    _required = ("MOVESAFE_KEY", "SECRET_KEY", "MOVESAFE_ADMIN_NOME",
                 "MOVESAFE_ADMIN_EMAIL", "MOVESAFE_ADMIN_PASSWORD")
    _missing = [name for name in _required if not os.environ.get(name)]
    if _missing:
        raise RuntimeError("Variáveis de ambiente obrigatórias em produção: " + ", ".join(_missing))

CHAVE = os.environ.get("MOVESAFE_KEY") or secrets.token_urlsafe(32)
SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_urlsafe(48)
ADMIN_NOME = os.environ.get("MOVESAFE_ADMIN_NOME", "Profissional Teste")
ADMIN_EMAIL = os.environ.get("MOVESAFE_ADMIN_EMAIL", "teste@movesafe.pt")
ADMIN_PASSWORD = os.environ.get("MOVESAFE_ADMIN_PASSWORD", "123456")

ZONAS = {"segura", "limite", "sobrecarga"}
CAMPOS = ["sessao_id", "timestamp", "temperatura", "fc", "rmssd",
          "emg_rms", "fadiga_pct", "zona", "alerta_ativo"]
