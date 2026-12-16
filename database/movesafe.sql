-- --------------------------------------------------------
-- MoveSafe - Esquema da base de dados (PostgreSQL / Neon)
-- --------------------------------------------------------

CREATE TABLE IF NOT EXISTS profissionais (
    id SERIAL PRIMARY KEY,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS doentes (
    id SERIAL PRIMARY KEY,
    codigo_clinico TEXT,
    idade INTEGER,
    patologia TEXT,
    protocolo TEXT,
    profissional_id INTEGER REFERENCES profissionais(id) ON DELETE RESTRICT
);

-- Migração idempotente para bases de dados já existentes.
ALTER TABLE doentes
    ADD COLUMN IF NOT EXISTS profissional_id INTEGER
    REFERENCES profissionais(id) ON DELETE RESTRICT;

-- Doentes: arquivar em vez de apagar, preservando o histórico.
ALTER TABLE doentes
    ADD COLUMN IF NOT EXISTS arquivado BOOLEAN NOT NULL DEFAULT FALSE;

CREATE INDEX IF NOT EXISTS ix_doentes_profissional_arquivado_codigo
    ON doentes (profissional_id, arquivado, codigo_clinico);

CREATE TABLE IF NOT EXISTS sessoes (
    id SERIAL PRIMARY KEY,
    doente_id INTEGER REFERENCES doentes(id),
    data TEXT,
    hora_inicio TEXT,
    duracao_min INTEGER,
    profissional TEXT
);

CREATE TABLE IF NOT EXISTS registos (
    id SERIAL PRIMARY KEY,
    sessao_id INTEGER REFERENCES sessoes(id),
    timestamp TEXT,
    temperatura REAL,
    fc INTEGER,
    rmssd REAL,
    emg_rms REAL,
    fadiga_pct REAL,
    zona TEXT,
    alerta_ativo BOOLEAN
);

-- Sessões de reabilitação: estado ('ativa' ou 'terminada') e hora de fim.
ALTER TABLE sessoes
    ADD COLUMN IF NOT EXISTS estado TEXT NOT NULL DEFAULT 'terminada';

ALTER TABLE sessoes
    ADD COLUMN IF NOT EXISTS hora_fim TEXT;

-- Um doente só pode ter uma sessão ativa de cada vez.
CREATE UNIQUE INDEX IF NOT EXISTS ux_sessao_ativa_por_doente
    ON sessoes (doente_id)
    WHERE estado = 'ativa';

-- Índices para consultas frequentes do dashboard e histórico.
CREATE INDEX IF NOT EXISTS ix_registos_sessao_id_id
    ON registos (sessao_id, id DESC);

CREATE INDEX IF NOT EXISTS ix_registos_sessao_timestamp
    ON registos (sessao_id, timestamp);

-- Eventos persistentes de alerta.
CREATE TABLE IF NOT EXISTS alertas (
    id BIGSERIAL PRIMARY KEY,
    sessao_id INTEGER NOT NULL REFERENCES sessoes(id),
    registo_id INTEGER NOT NULL REFERENCES registos(id),
    timestamp TEXT NOT NULL,
    tipo TEXT NOT NULL,
    mensagem TEXT NOT NULL,
    reconhecido BOOLEAN NOT NULL DEFAULT FALSE,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_alertas_sessao_id
    ON alertas (sessao_id, id DESC);
