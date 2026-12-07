# Contrato de Comunicação — MoveSafe
 
## 1. Estrutura dos dados
 
O Servidor 1 deverá enviar os dados ao Servidor 2 através de um pedido HTTP POST, utilizando JSON.
 
```json
{
  "sessao_id": 1,
  "timestamp": "2026-11-17T10:30:01",
  "temperatura": 36.8,
  "fc": 82,
  "rmssd": 35.2,
  "emg_rms": 0.42,
  "fadiga_pct": 41.0,
  "zona": "limite",
  "alerta_ativo": false
}
```
 
## 2. Descrição dos campos
 
|    Campo     |   Tipo  |                    Descrição                      |
|--------------|---------|---------------------------------------------------|
| sessao_id    | Integer | Número da sessão de reabilitação em curso (ver    | 
|              |         |                    secção 5)                      |
| timestamp    | String  | Data e hora do registo                            |
| temperatura  | Float   | Temperatura corporal                              |
| fc           | Integer | Frequência cardíaca                               |
| rmssd        | Float   | Indicador de variabilidade da frequência cardíaca |
| emg_rms      | Float   | Valor RMS do sinal EMG                            |
| fadiga_pct   | Float   | Percentagem estimada de fadiga                    |
| zona         | String  | Classificação da zona de esforço                  |
| alerta_ativo | Boolean | Indica se existe um alerta ativo                  |
 
## 3. Valores permitidos
 
O campo `zona` só poderá assumir um dos seguintes valores:
 
- `segura`
- `limite`
- `sobrecarga`
 
O campo `alerta_ativo` deverá ser um valor booleano (`true` ou `false`).
 
## 4. Comunicação entre servidores
 
- **Método HTTP:** POST
- **Formato:** JSON
- **Endpoint:** `/api/dados`
- **Frequência de envio:** 1 envio por segundo (1 Hz).
- **Servidor emissor:** Servidor 1.
- **Servidor recetor:** Servidor 2.
- **Autenticação:** cabeçalho `X-API-Key` com a chave combinada.
- **Cabeçalho do conteúdo:** `Content-Type: application/json`.
 
O endereço completo será:
 
`https://teudominio/api/dados`
 
O domínio será definido quando o Servidor 2 estiver alojado.
 
## 5. Sessão de reabilitação (`sessao_id`)
 
O `sessao_id` **não é fixo**. É o número da sessão de reabilitação que o
profissional de saúde inicia no site, na ficha do doente. O número aparece no
dashboard dessa sessão e na ficha do doente.
 
Fluxo em cada sessão:
 
1. O profissional inicia a sessão no site e lê o número (por exemplo, 7).
2. O Servidor 1 é configurado com esse número (de preferência como parâmetro
   de arranque, para não ser preciso alterar o código).
3. Só depois começa a transmissão, com `"sessao_id": 7` em todos os pacotes.
4. Quando o profissional termina a sessão no site, o Servidor 2 deixa de
   aceitar dados dessa sessão.
 
Cada pacote fica assim ligado à sessão e ao doente certos.
 
## 6. Respostas do Servidor 2
 
|  Código |                           Significado                             |
|---------|-------------------------------------------------------------------|
| 201     | Pacote gardado.                                                   |
| 400     | JSON inválido, campo em falta, `zona` inválida ou `sessao_id` que | 
|         | não é um número inteiro. A resposta indica o erro.                |
| 401     | Chave `X-API-Key` em falta ou errada.                             |
| 404     | A sessão indicada em `sessao_id` não existe.                      |
| 409     | A sessão já foi terminada. O Servidor 1 deve **parar de enviar**. |
 
Notas para o Servidor 1:
 
- Com `409`, parar a transmissão (a sessão acabou). Continuar a enviar só gera pedidos recusados.
- Com `404`, o número da sessão está errado. Confirmar o número no dashboard.
- Com `401`, confirmar a chave.
 