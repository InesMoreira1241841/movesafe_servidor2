# MoveSafe — Servidor 2

## Requisitos
- Python 3.10+ (recomendado 3.11/3.12 para maior compatibilidade)
- PostgreSQL

## Instalação local (PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DATABASE_URL="postgresql://..."
$env:MOVESAFE_KEY="uma-chave-partilhada-com-o-servidor-1"
$env:SECRET_KEY="uma-chave-aleatoria-longa"
$env:MOVESAFE_ADMIN_NOME="Profissional de teste"
$env:MOVESAFE_ADMIN_EMAIL="teste@movesafe.pt"
$env:MOVESAFE_ADMIN_PASSWORD="altera-esta-palavra-passe"
python app.py
```

Na primeira execução local (`python app.py`), a aplicação aplica o esquema e cria o utilizador inicial se a tabela de profissionais estiver vazia. Em alojamento por importação WSGI/serverless, aplica `database/movesafe.sql` manualmente antes do deploy. O `.env.example` é apenas um modelo: as variáveis têm de ser configuradas no ambiente; o projeto não carrega `.env` automaticamente. Não utilizar credenciais de teste em produção.

## Testes
```powershell
python -m unittest discover -s tests -v
```

## Simulador
```powershell
python simulador.py http://127.0.0.1:5000 A_TUA_CHAVE 1 normal
```
Cenários disponíveis: `normal`, `fadiga`, `sobrecarga`, `falha`. Os dados são sintéticos e servem apenas para testes de integração; não representam dados fisiológicos reais nem validam algoritmos clínicos.

## Alterações incluídas nesta versão
- Validação de tipo, formato, finitude e limites técnicos de transporte no payload.
- Comparação segura da chave da API.
- Inserção transacional com bloqueio da sessão, reduzindo a corrida entre receção de dados e terminação.
- Registo persistente de eventos quando um alerta passa de inativo para ativo.
- Endpoint de consulta de alertas.
- Limite e paginação básica na consulta histórica.
- Evita pedidos sobrepostos no dashboard e identifica ausência de novas amostras.
- Simulador com cenários, timeout e paragem em sessão terminada.
- Logout alterado para POST.
- Segredos aleatórios no desenvolvimento e validação de variáveis obrigatórias em produção.
- Inicialização da base de dados removida do ciclo de requisições.

## Limitações conhecidas — não considerar pronto para utilização clínica
1. A aplicação ainda não implementa autorização por profissional/propriedade do doente; utilizadores autenticados podem potencialmente consultar dados de outros profissionais.
2. Foi acrescentada proteção CSRF baseada em token de sessão aos formulários POST existentes. Deve ser revista sempre que forem adicionados novos formulários/rotas e testada no ambiente real.
3. Os limites numéricos na API são barreiras técnicas amplas para rejeitar valores obviamente inválidos, não intervalos clínicos nem critérios de segurança. Devem ser revistos com a equipa do Servidor 1 e responsáveis clínicos.
4. A criação do evento de alerta depende da transição `alerta_ativo: false -> true`; o Servidor 1 deve enviar estados coerentes. Não existe ainda confirmação/reconhecimento do alerta na interface.
5. A análise dos sinais, a validade do RMSSD, EMG, fadiga e zonas não pode ser verificada neste repositório, pois pertence ao Servidor 1.
6. Não existe ainda IA nesta versão.
7. É necessária uma estratégia de migrações versionadas, testes de carga, backups, auditoria, política de retenção, limitação de tentativas de login e validação de segurança.
8. O dashboard continua a assumir que a sessão é acessível ao profissional autenticado; implementar autorização por proprietário antes de utilização multiutilizador.

Esta versão é uma base de desenvolvimento e testes. Não utilizar para decisões clínicas nem com dados reais de saúde sem validação técnica, clínica, de segurança e regulamentar.
