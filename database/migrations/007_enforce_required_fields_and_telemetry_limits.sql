-- MoveSafe - Migração 007
-- Reforça os campos obrigatórios dos doentes e os limites da telemetria.

-- 1. Tornar obrigatórios os dados essenciais dos doentes.

ALTER TABLE public.doentes
    ALTER COLUMN codigo_clinico SET NOT NULL,
    ALTER COLUMN idade SET NOT NULL,
    ALTER COLUMN patologia SET NOT NULL,
    ALTER COLUMN protocolo SET NOT NULL;

-- 2. Validar os limites técnicos da frequência cardíaca.

ALTER TABLE public.registos
    ADD CONSTRAINT ck_registos_fc
    CHECK (fc BETWEEN 20 AND 250);

-- 3. Validar os limites técnicos do RMSSD.

ALTER TABLE public.registos
    ADD CONSTRAINT ck_registos_rmssd
    CHECK (rmssd BETWEEN 0 AND 500);

-- 4. Validar os limites técnicos do EMG RMS.

ALTER TABLE public.registos
    ADD CONSTRAINT ck_registos_emg_rms
    CHECK (emg_rms BETWEEN 0 AND 100000);

-- 5. Validar os limites percentuais da fadiga.

ALTER TABLE public.registos
    ADD CONSTRAINT ck_registos_fadiga_pct
    CHECK (fadiga_pct BETWEEN 0 AND 100);