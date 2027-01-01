-- MoveSafe - Migração 006
-- Garante que o código clínico é único em todo o MoveSafe.

ALTER TABLE public.doentes
    ADD CONSTRAINT uq_doentes_codigo_clinico
    UNIQUE (codigo_clinico);