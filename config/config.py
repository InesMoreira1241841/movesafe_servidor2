# --------------------------------------------------------------------
# Configurações globais da aplicação (equivalente ao config.php)
# Os segredos NÃO ficam aqui: vêm das variáveis de ambiente (Vercel / .env)
# --------------------------------------------------------------------
import os

APP_NAME = "MoveSafe"
APP_VERSION = "1.0.0"
APP_COPYRIGHT = "Copyright 2026 ©"

# Base de dados (PostgreSQL / Neon)
DATABASE_URL = os.environ.get("DATABASE_URL")

# Segurança: chave que o Servidor 1 envia no cabeçalho X-API-Key
CHAVE = os.environ.get("MOVESAFE_KEY", "chave-de-teste")

# Segurança: chave que assina o cookie de sessão do login.
# No Vercel TEM de ser definida (um texto longo e aleatório).
SECRET_KEY = os.environ.get("SECRET_KEY", "so-para-testes-locais")

# Conta de profissional criada automaticamente quando ainda não existe nenhuma.
# No Vercel define estas duas variáveis ANTES do primeiro deploy.
ADMIN_NOME = os.environ.get("MOVESAFE_ADMIN_NOME", "Profissional Teste")
ADMIN_EMAIL = os.environ.get("MOVESAFE_ADMIN_EMAIL", "teste@movesafe.pt")
ADMIN_PASSWORD = os.environ.get("MOVESAFE_ADMIN_PASSWORD", "123456")

# Contrato JSON com a Pessoa 2 (ver contrato.md)
ZONAS = {"segura", "limite", "sobrecarga"}
CAMPOS = ["sessao_id", "timestamp", "temperatura", "fc", "rmssd",
          "emg_rms", "fadiga_pct", "zona", "alerta_ativo"]
