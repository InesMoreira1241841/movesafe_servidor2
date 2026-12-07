-- --------------------------------------------------------
-- MoveSafe - Esquema da base de dados (PostgreSQL / Neon)
-- Este ficheiro é lido automaticamente pela aplicação (iniciar_bd)
-- e também pode ser corrido à mão no editor SQL do Neon.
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
    protocolo TEXT
);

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

-- Doentes: arquivar em vez de apagar (preserva o histórico)
ALTER TABLE doentes ADD COLUMN IF NOT EXISTS arquivado BOOLEAN NOT NULL DEFAULT FALSE;

-- Sessões de reabilitação: estado ('ativa' ou 'terminada') e hora de fim.
-- As sessões que já existiam ficam 'terminada'.
ALTER TABLE sessoes ADD COLUMN IF NOT EXISTS estado TEXT NOT NULL DEFAULT 'terminada';
ALTER TABLE sessoes ADD COLUMN IF NOT EXISTS hora_fim TEXT;

-- Um doente só pode ter uma sessão ativa de cada vez
CREATE UNIQUE INDEX IF NOT EXISTS ux_sessao_ativa_por_doente ON sessoes (doente_id) WHERE estado = 'ativa';
