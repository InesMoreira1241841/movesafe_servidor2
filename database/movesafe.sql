-- ========================================================
-- MoveSafe - Esquema consolidado da base de dados
-- PostgreSQL / Neon
--
-- Este ficheiro representa a estrutura final da base de dados
-- para uma instalação nova do MoveSafe.
--
-- As migrações individuais encontram-se em database/migrations.
-- ========================================================


-- ========================================================
-- 1. PROFISSIONAIS
-- ========================================================

CREATE TABLE IF NOT EXISTS profissionais (
    id SERIAL PRIMARY KEY,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
);


-- ========================================================
-- 2. DOENTES
-- ========================================================

CREATE TABLE IF NOT EXISTS doentes (
    id SERIAL PRIMARY KEY,
    codigo_clinico TEXT NOT NULL UNIQUE,
    idade INTEGER NOT NULL,
    patologia TEXT NOT NULL,
    protocolo TEXT NOT NULL,
    arquivado BOOLEAN NOT NULL DEFAULT FALSE,
    profissional_id INTEGER NOT NULL
        REFERENCES profissionais(id) ON DELETE RESTRICT,

    CONSTRAINT ck_doentes_idade
        CHECK (idade IS NULL OR idade BETWEEN 0 AND 120),

    CONSTRAINT ck_doentes_codigo_clinico_formato
        CHECK (codigo_clinico ~ '^[A-Z0-9-]{3,30}$'),

    CONSTRAINT ck_doentes_patologia_comprimento
        CHECK (char_length(patologia) BETWEEN 1 AND 150),

    CONSTRAINT ck_doentes_protocolo_comprimento
        CHECK (char_length(protocolo) BETWEEN 1 AND 200)
);


-- ========================================================
-- 3. SESSÕES DE REABILITAÇÃO
-- ========================================================

CREATE TABLE IF NOT EXISTS sessoes (
    id SERIAL PRIMARY KEY,
    doente_id INTEGER NOT NULL
        REFERENCES doentes(id) ON DELETE RESTRICT,
    data TEXT,
    hora_inicio TEXT,
    duracao_min INTEGER,
    profissional TEXT,
    estado TEXT NOT NULL DEFAULT 'terminada',
    hora_fim TEXT,

    CONSTRAINT ck_sessoes_estado
        CHECK (estado IN ('ativa', 'terminada')),

    CONSTRAINT ck_sessoes_duracao
        CHECK (duracao_min IS NULL OR duracao_min >= 0)
);


-- ========================================================
-- 4. REGISTOS DE TELEMETRIA
-- ========================================================

CREATE TABLE IF NOT EXISTS registos (
    id SERIAL PRIMARY KEY,
    sessao_id INTEGER NOT NULL
        REFERENCES sessoes(id),
    timestamp TEXT NOT NULL,
    temperatura REAL NOT NULL,
    fc INTEGER NOT NULL,
    rmssd REAL NOT NULL,
    emg_rms REAL NOT NULL,
    fadiga_pct REAL NOT NULL,
    zona TEXT NOT NULL,
    alerta_ativo BOOLEAN NOT NULL,

    CONSTRAINT uq_registos_sessao_id
        UNIQUE (sessao_id, id),

    CONSTRAINT ck_registos_zona
        CHECK (zona IN ('segura', 'limite', 'sobrecarga')),

    CONSTRAINT ck_registos_temperatura
        CHECK (temperatura BETWEEN 20 AND 50),

    CONSTRAINT ck_registos_fc
        CHECK (fc BETWEEN 20 AND 250),

    CONSTRAINT ck_registos_rmssd
        CHECK (rmssd BETWEEN 0 AND 500),

    CONSTRAINT ck_registos_emg_rms
        CHECK (emg_rms BETWEEN 0 AND 100000),

    CONSTRAINT ck_registos_fadiga_pct
        CHECK (fadiga_pct BETWEEN 0 AND 100),

    CONSTRAINT ck_registos_timestamp_comprimento
        CHECK (char_length(timestamp) BETWEEN 1 AND 40),

    CONSTRAINT ck_registos_sessao_id_positivo
        CHECK (sessao_id > 0)
);


-- ========================================================
-- 5. ALERTAS
-- ========================================================

CREATE TABLE IF NOT EXISTS alertas (
    id BIGSERIAL PRIMARY KEY,
    sessao_id INTEGER NOT NULL
        REFERENCES sessoes(id),
    registo_id INTEGER NOT NULL
        REFERENCES registos(id),
    timestamp TEXT NOT NULL,
    tipo TEXT NOT NULL,
    mensagem TEXT NOT NULL,
    reconhecido BOOLEAN NOT NULL DEFAULT FALSE,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_alertas_sessao_registo
        FOREIGN KEY (sessao_id, registo_id)
        REFERENCES registos(sessao_id, id)
);


-- ========================================================
-- 6. ÍNDICES
-- ========================================================

-- Pesquisa de doentes por profissional e estado de arquivo.
CREATE INDEX IF NOT EXISTS ix_doentes_profissional_arquivado_codigo
    ON doentes (profissional_id, arquivado, codigo_clinico);

-- Impede mais do que uma sessão ativa por doente.
CREATE UNIQUE INDEX IF NOT EXISTS ux_sessao_ativa_por_doente
    ON sessoes (doente_id)
    WHERE estado = 'ativa';

-- Otimização das consultas de telemetria.
CREATE INDEX IF NOT EXISTS ix_registos_sessao_id_id
    ON registos (sessao_id, id DESC);

CREATE INDEX IF NOT EXISTS ix_registos_sessao_timestamp
    ON registos (sessao_id, timestamp);

-- Otimização da consulta do histórico de alertas.
CREATE INDEX IF NOT EXISTS ix_alertas_sessao_id
    ON alertas (sessao_id, id DESC);


-- ========================================================
-- FIM DO ESQUEMA CONSOLIDADO
-- ========================================================