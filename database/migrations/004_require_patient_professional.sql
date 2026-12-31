-- MoveSafe - Migração 004
-- Torna obrigatória a associação de cada doente a um profissional.

ALTER TABLE public.doentes
    ALTER COLUMN profissional_id SET NOT NULL;