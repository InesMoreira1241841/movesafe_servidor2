-- MoveSafe - Migração 001

-- Criação da tabela de alertas e dos índices de consulta.
-- Armazena os alertas associados a cada sessão de reabilitação.

CREATE TABLE IF NOT EXISTS public.alertas (
    id BIGSERIAL PRIMARY KEY,
    sessao_id INTEGER NOT NULL REFERENCES public.sessoes(id),
    registo_id INTEGER NOT NULL REFERENCES public.registos(id),
    timestamp TEXT NOT NULL,
    tipo TEXT NOT NULL,
    mensagem TEXT NOT NULL,
    reconhecido BOOLEAN NOT NULL DEFAULT FALSE,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Acelera a consulta dos registos de uma sessão por ordem inversa.

CREATE INDEX IF NOT EXISTS ix_registos_sessao_id_id
    ON public.registos (sessao_id, id DESC);

-- Acelera a pesquisa dos registos pelo timestamp da sessão.

CREATE INDEX IF NOT EXISTS ix_registos_sessao_timestamp
    ON public.registos (sessao_id, timestamp);

-- Acelera a consulta dos alertas associados a uma sessão.

CREATE INDEX IF NOT EXISTS ix_alertas_sessao_id
    ON public.alertas (sessao_id, id DESC);