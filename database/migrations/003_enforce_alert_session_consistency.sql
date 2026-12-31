-- MoveSafe - Migração 003
-- Garante que cada alerta pertence à mesma sessão do registo associado.

-- 1. Criar uma restrição de unicidade sobre a sessão e o registo.

ALTER TABLE public.registos
    ADD CONSTRAINT uq_registos_sessao_id
    UNIQUE (sessao_id, id);

-- 2. Garantir que o registo associado ao alerta pertence à sessão indicada.

ALTER TABLE public.alertas
    ADD CONSTRAINT fk_alertas_sessao_registo
    FOREIGN KEY (sessao_id, registo_id)
    REFERENCES public.registos (sessao_id, id);

