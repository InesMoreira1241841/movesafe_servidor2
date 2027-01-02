# MoveSafe — Servidor 2

## Sistema Vestível de Telemetria Multiparamétrica para Monitorização Contínua em Sessões de Reabilitação

O **MoveSafe** é um sistema de telemetria desenvolvido para apoiar a monitorização de parâmetros fisiológicos e musculares durante sessões de reabilitação.

O Servidor 2 é responsável por receber, validar, armazenar e disponibilizar os dados enviados pelo Servidor 1, permitindo ao profissional acompanhar a evolução da sessão através de uma interface web.

O sistema organiza a informação em três zonas de esforço:

- **Segura (`segura`)** — valores enquadrados na zona de esforço segura.
- **Limite (`limite`)** — valores que indicam aproximação aos limites definidos.
- **Sobrecarga (`sobrecarga`)** — valores associados a uma situação de sobrecarga.

> O MoveSafe é um projeto académico de engenharia biomédica. Os limites implementados são critérios técnicos de validação e não constituem, por si só, limites clínicos ou recomendações médicas.

---

## 1. Objetivos

O Servidor 2 tem como principais objetivos:

- Receber dados de telemetria enviados pelo Servidor 1.
- Validar os dados recebidos antes do seu armazenamento.
- Associar os registos às respetivas sessões de reabilitação.
- Armazenar os dados numa base de dados PostgreSQL.
- Disponibilizar informação atualizada através de um dashboard.
- Apresentar gráficos de evolução dos parâmetros monitorizados.
- Registar e consultar eventos de alerta.
- Permitir a gestão de profissionais, doentes e sessões.
- Garantir que cada profissional apenas acede aos dados dos seus próprios doentes.

## 2. Arquitetura e tecnologias

O projeto utiliza as seguintes tecnologias:

|  Tecnologia  |               Finalidade               |
|--------------|----------------------------------------|
| Python       | Linguagem principal                    |
| Flask        | Framework para a aplicação web e API   |
| PostgreSQL   | Sistema de gestão da base de dados     |
| Neon         | Alojamento da base de dados PostgreSQL |
| HTML e CSS   | Estrutura e apresentação da interface  |
| JavaScript   | Atualização dinâmica do dashboard      |
| Git e GitHub | Controlo de versões e gestão do código |
| Vercel       | Alojamento e deployment da aplicação   |

### Arquitetura geral

O funcionamento do sistema pode ser resumido da seguinte forma:

1. O Servidor 1 recolhe e processa os sinais provenientes do sistema de monitorização.
2. O Servidor 1 envia os dados disponíveis para o endpoint de telemetria do Servidor 2.
3. O Servidor 2 valida os dados recebidos.
4. Os registos são associados à sessão correspondente e armazenados na base de dados.
5. O dashboard permite ao profissional acompanhar os parâmetros e os eventos de alerta.

## 3. Estrutura do projeto

A estrutura principal do repositório está organizada em:

```text
movesafe_servidor2/
│
├── app.py
├── simulador.py
├── README.md
│
├── database/
│   ├── movesafe.sql
│   └── migrations/
│       └── (migrações 001 a 008)
│
├── privado/
│   ├── api.py
│   ├── doentes.py
│   ├── sessoes.py
│   ├── historico.py
│   ├── home.py
│   └── includes/
│       └── funcoes.py
│
├── assets/
│   ├── css/
│   ├── js/
│   └── img/
│
└── tests/
    ├── test_api.py
    ├── test_csrf.py
    ├── test_operacoes_sessoes.py
    ├── test_seguranca_doentes.py
    ├── test_validacoes.py
    └── test_validacoes_utilizador.py
```

A estrutura apresentada destaca os principais ficheiros e diretórios. Podem existir outros ficheiros auxiliares no repositório.

## 4. Requisitos

Para executar o projeto localmente são necessários:

- Python 3.10 ou superior.
- PostgreSQL ou uma base de dados PostgreSQL acessível através de uma ligação.
- Git.

## 5. Instalação e execução local

### 5.1. Obter o projeto

Clonar o repositório:

```powershell
git clone https://github.com/InesMoreira1241841/movesafe_servidor2.git
cd movesafe_servidor2
```

### 5.2. Criar um ambiente virtual

```powershell
python -m venv venv
```

Ativar o ambiente virtual:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5.3. Instalar as dependências

```powershell
pip install -r requirements.txt
```

### 5.4. Configurar as variáveis de ambiente

A aplicação necessita de variáveis de ambiente para a ligação à base de dados, segurança e configuração do profissional inicial.

| Variável | Descrição |
|---|---|
| `DATABASE_URL` | Ligação à base de dados PostgreSQL |
| `SECRET_KEY` | Chave utilizada para a segurança das sessões Flask |
| `MOVESAFE_KEY` | Chave partilhada para autenticar os pedidos do Servidor 1 |
| `MOVESAFE_ADMIN_NOME` | Nome do profissional inicial |
| `MOVESAFE_ADMIN_EMAIL` | Email do profissional inicial |
| `MOVESAFE_ADMIN_PASSWORD` | Palavra-passe do profissional inicial |

Os valores devem ser definidos no ambiente de execução. Não devem ser publicados no GitHub.

O ficheiro `.env.example`, quando utilizado, serve apenas como modelo de configuração. A aplicação não carrega automaticamente um ficheiro `.env`.

### 5.5. Executar a aplicação

Com o ambiente virtual ativo e as variáveis configuradas:

```powershell
python app.py
```

No arranque local, a aplicação executa a inicialização da base de dados através de `iniciar_bd()`.

Quando ainda não existe nenhum profissional registado, a inicialização pode criar o profissional inicial com os dados definidos nas variáveis de ambiente.

A aplicação pode depois ser acedida através do endereço local indicado pelo Flask.

## 6. Base de dados

O projeto utiliza PostgreSQL, com alojamento através do Neon.

A base de dados contém cinco tabelas principais:

| Tabela | Responsabilidade |
|---|---|
| `profissionais` | Informação e autenticação dos profissionais |
| `doentes` | Informação dos doentes acompanhados |
| `sessoes` | Sessões de reabilitação |
| `registos` | Dados de telemetria recebidos |
| `alertas` | Eventos de alerta associados aos registos |

### 6.1. Esquema consolidado

O ficheiro `database/movesafe.sql` contém a definição consolidada da estrutura da base de dados, incluindo tabelas, restrições e índices.

Este ficheiro é utilizado na inicialização local e serve também como referência para a estrutura esperada numa instalação nova.

### 6.2. Migrações

O diretório `database/migrations/` contém as migrações versionadas que documentam a evolução da estrutura da base de dados.

As migrações existentes abrangem, entre outros aspetos:

- Criação e estruturação dos alertas.
- Restrições de integridade dos dados.
- Consistência entre alertas, registos e sessões.
- Associação obrigatória dos doentes aos profissionais.
- Unicidade dos códigos clínicos.
- Validação de campos obrigatórios e limites técnicos.
- Validação dos formatos textuais e identificadores de sessão.

As migrações devem ser consideradas pela ordem numérica.

**Em produção**, a preparação ou atualização da base de dados deve ser feita como etapa de deployment, aplicando as migrações adequadas. A aplicação não executa automaticamente todas as migrações durante os pedidos HTTP.

Não se deve executar indiscriminadamente o esquema consolidado sobre uma base de dados existente sem verificar previamente o seu estado.

## 7. Comunicação entre Servidor 1 e Servidor 2

A comunicação entre os dois servidores é realizada através de pedidos HTTP.

O Servidor 2 disponibiliza o endpoint:

```text
POST /api/dados
```

O endpoint recebe dados de telemetria em formato JSON.

### 7.1. Dados recebidos

O formato esperado inclui os seguintes campos:

| Campo | Descrição |
|---|---|
| `sessao_id` | Identificador da sessão |
| `timestamp` | Instante associado ao registo |
| `temperatura` | Temperatura |
| `fc` | Frequência cardíaca |
| `rmssd` | Parâmetro de variabilidade da frequência cardíaca |
| `emg_rms` | Valor RMS do sinal electromiográfico |
| `fadiga_pct` | Percentagem de fadiga |
| `zona` | Zona de esforço |
| `alerta_ativo` | Indicação da existência de um alerta ativo |

### 7.2. Autenticação da API

Os pedidos de telemetria devem incluir o cabeçalho:

```text
X-API-Key: A_TUA_CHAVE
```

A chave deve corresponder ao valor configurado na variável `MOVESAFE_KEY`.

O endpoint valida a autenticação e os dados recebidos antes de os armazenar.

### 7.3. Validação e armazenamento

O Servidor 2 verifica, entre outros aspetos:

- A validade do formato dos dados.
- A presença dos campos obrigatórios.
- Os limites técnicos definidos para os parâmetros.
- A existência da sessão associada.
- O estado da sessão.
- A consistência dos dados antes da inserção.

Os registos são armazenados na tabela `registos`.

Quando são identificadas condições de alerta, os respetivos eventos podem ser registados na tabela `alertas`, evitando a criação repetida de eventos para a mesma condição, de acordo com a lógica implementada.

## 8. Funcionalidades implementadas

### 8.1. Autenticação e gestão de profissionais

- Autenticação de profissionais.
- Gestão de sessões de utilizador.
- Proteção das rotas privadas.
- Encerramento de sessão através de pedido POST.

### 8.2. Gestão de doentes

- Registo de doentes.
- Consulta de doentes.
- Edição da informação dos doentes.
- Arquivo e recuperação de doentes.
- Geração de um código interno sequencial para identificação.

### 8.3. Gestão de sessões

- Início de sessões de reabilitação.
- Consulta de sessões.
- Terminação de sessões.
- Proteção contra a criação de sessões ativas duplicadas para o mesmo doente.
- Impedimento de iniciar sessões para doentes arquivados.

### 8.4. Dashboard de monitorização

O dashboard disponibiliza visualização dos parâmetros de telemetria, incluindo:

- Temperatura.
- Frequência cardíaca.
- RMSSD.
- EMG RMS.

Inclui ainda atualização periódica dos dados e apresentação dos eventos de alerta associados à sessão.

### 8.5. Sistema de alertas

- Registo persistente de eventos de alerta.
- Associação dos alertas às respetivas sessões e registos.
- Consulta do histórico de alertas.
- Apresentação dos eventos no dashboard.
- Possibilidade de ativar o som de alerta na interface.

### 8.6. Histórico

O sistema disponibiliza informação histórica das sessões, permitindo consultar dados agregados, como médias, máximos, número de registos, alertas e distribuição dos registos pelas zonas de esforço.

## 9. Segurança

A segurança foi considerada na implementação da aplicação e no acesso aos dados.

### 9.1. Isolamento dos dados por profissional

Cada profissional apenas pode consultar e gerir os seus próprios doentes.

O acesso às sessões também é validado através da associação entre a sessão, o doente e o profissional responsável.

A aplicação não depende apenas da interface para restringir o acesso: as consultas à base de dados incluem verificações de propriedade.

### 9.2. Proteção das rotas

- As áreas privadas exigem autenticação.
- As operações POST da aplicação estão protegidas contra CSRF.
- A ingestão de telemetria utiliza autenticação própria através de `X-API-Key`.
- As palavras-passe são armazenadas através de hash, e não em texto simples.

### 9.3. Configuração segura

- As chaves e palavras-passe são fornecidas através de variáveis de ambiente.
- Os cookies de sessão utilizam configurações de segurança.
- Os dados de cada profissional são isolados dos restantes utilizadores.

## 10. Testes

O projeto inclui testes automatizados para verificar o funcionamento de diferentes componentes.

Para executar a suite de testes:

```powershell
python -m unittest discover -s tests -v
```

Os testes abrangem:

- Validação dos pedidos à API.
- Autenticação da API.
- Criação e consistência dos alertas.
- Proteção CSRF.
- Operações sobre sessões.
- Isolamento dos dados por profissional.
- Validação dos dados dos utilizadores e dos doentes.

## 11. Simulador de telemetria

O projeto inclui o ficheiro `simulador.py`, que permite simular o envio de dados para o Servidor 2.

Exemplo de execução local:

```powershell
python simulador.py http://127.0.0.1:5000 A_TUA_CHAVE 1 normal
```

O simulador permite testar diferentes cenários:

- `normal`
- `fadiga`
- `sobrecarga`
- `falha`

A chave utilizada deve corresponder à variável `MOVESAFE_KEY` configurada no Servidor 2.

## 12. Deployment

O projeto utiliza GitHub para controlo de versões e Vercel para alojamento da aplicação.

O deployment deve garantir que:

- As variáveis de ambiente necessárias estão configuradas.
- A base de dados está preparada com a estrutura correspondente à versão da aplicação.
- As migrações necessárias foram aplicadas antes de utilizar funcionalidades que dependam das alterações.
- O serviço de base de dados está acessível.
- A aplicação está configurada para funcionar no ambiente de produção.

A inicialização local da base de dados não deve ser confundida com o processo de atualização da base de dados em produção.

## 13. Limitações e trabalho futuro

Apesar das funcionalidades implementadas, existem aspetos que podem ser desenvolvidos em versões futuras:

1. **Inteligência Artificial:** desenvolvimento de funcionalidades de análise e interpretação dos dados de telemetria, com vista a apoiar a identificação de padrões e tendências.
2. **Reconhecimento de alertas:** desenvolvimento ou conclusão de mecanismos de reconhecimento e gestão de alertas pelo profissional, caso não estejam disponíveis na interface.
3. **Evolução da monitorização:** melhoria da visualização e análise longitudinal dos parâmetros fisiológicos e musculares.
4. **Validação clínica:** avaliação dos limites, algoritmos e critérios de interpretação com base em validação clínica adequada.
5. **Evolução da infraestrutura:** automatização e reforço dos processos de aplicação e verificação das migrações.
6. **Testes adicionais:** ampliação dos testes de integração e validação em condições de utilização mais próximas do cenário real.

A validação dos sinais e dos algoritmos de processamento provenientes do sistema de aquisição é da responsabilidade do Servidor 1. O Servidor 2 recebe e valida os dados de acordo com as regras técnicas implementadas.

---

## 14. Estado do projeto

O Servidor 2 dispõe de uma estrutura funcional para receção e armazenamento de telemetria, gestão de doentes e sessões, monitorização através de dashboard, histórico de alertas e controlo de acesso por profissional.

O desenvolvimento continua orientado para melhorar a robustez, a documentação, a análise dos dados e a integração de funcionalidades futuras.

**MoveSafe — Tecnologia do momento, confiança em cada movimento.**