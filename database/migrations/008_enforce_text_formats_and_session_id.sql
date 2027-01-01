-- MoveSafe - Migração 008
-- Reforça os formatos dos dados textuais e a identificação das sessões.

-- 1. Validar o formato do código clínico.

ALTER TABLE public.doentes
    ADD CONSTRAINT ck_doentes_codigo_clinico_formato
    CHECK (codigo_clinico ~ '^[A-Z0-9-]{3,30}$');

-- 2. Limitar o comprimento da patologia.

ALTER TABLE public.doentes
    ADD CONSTRAINT ck_doentes_patologia_comprimento
    CHECK (char_length(patologia) BETWEEN 1 AND 150);

-- 3. Limitar o comprimento do protocolo.

ALTER TABLE public.doentes
    ADD CONSTRAINT ck_doentes_protocolo_comprimento
    CHECK (char_length(protocolo) BETWEEN 1 AND 200);

-- 4. Validar o preenchimento e comprimento do timestamp.

ALTER TABLE public.registos
    ADD CONSTRAINT ck_registos_timestamp_comprimento
    CHECK (char_length(timestamp) BETWEEN 1 AND 40);

-- 5. Garantir que o identificador da sessão é positivo.

ALTER TABLE public.registos
    ADD CONSTRAINT ck_registos_sessao_id_positivo
    CHECK (sessao_id > 0);