-- MoveSafe - Migração 002
-- Reforço das restrições de integridade da base de dados.

-- 1. Garantir que todos os registos de telemetria estão completos.

ALTER TABLE public.registos
    ALTER COLUMN sessao_id SET NOT NULL,
    ALTER COLUMN timestamp SET NOT NULL,
    ALTER COLUMN temperatura SET NOT NULL,
    ALTER COLUMN fc SET NOT NULL,
    ALTER COLUMN rmssd SET NOT NULL,
    ALTER COLUMN emg_rms SET NOT NULL,
    ALTER COLUMN fadiga_pct SET NOT NULL,
    ALTER COLUMN zona SET NOT NULL,
    ALTER COLUMN alerta_ativo SET NOT NULL;

-- 2. Validar as zonas de esforço permitidas.

ALTER TABLE public.registos
    ADD CONSTRAINT ck_registos_zona
    CHECK (zona IN ('segura', 'limite', 'sobrecarga'));

-- 3. Validar os estados possíveis das sessões.

ALTER TABLE public.sessoes
    ADD CONSTRAINT ck_sessoes_estado
    CHECK (estado IN ('ativa', 'terminada'));

-- 4. Validar a idade dos doentes, quando indicada.

ALTER TABLE public.doentes
    ADD CONSTRAINT ck_doentes_idade
    CHECK (idade IS NULL OR idade BETWEEN 0 AND 120);

-- 5. Impedir durações negativas nas sessões.

ALTER TABLE public.sessoes
    ADD CONSTRAINT ck_sessoes_duracao
    CHECK (duracao_min IS NULL OR duracao_min >= 0);

-- 6. Validar a temperatura corporal em graus Celsius.

ALTER TABLE public.registos
    ADD CONSTRAINT ck_registos_temperatura
    CHECK (temperatura BETWEEN 20 AND 50);