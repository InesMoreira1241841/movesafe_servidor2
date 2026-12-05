-- NOTA: dados de teste. Só são inseridos quando a tabela doentes está vazia.

INSERT INTO doentes (codigo_clinico, idade, patologia, protocolo)
VALUES ('DOENTE-TESTE', 60, 'Teste', 'Protocolo de teste');

INSERT INTO sessoes (doente_id, data, hora_inicio, duracao_min, profissional)
VALUES (1, to_char(now(), 'YYYY-MM-DD'), to_char(now(), 'HH24:MI:SS'), 0, 'Profissional Teste');
