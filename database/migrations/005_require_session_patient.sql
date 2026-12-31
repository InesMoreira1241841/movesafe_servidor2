-- MoveSafe - Migração 005
-- Torna obrigatória a associação de cada sessão a um doente.

ALTER TABLE public.sessoes
    ALTER COLUMN doente_id SET NOT NULL;