# Registro dos testes da Atividade 3

## Como executar o roteiro manual

1. Inicie o servidor recém-iniciado com `uv run flask --app app run --host=0.0.0.0 --port=5000`.
2. Abra `http://localhost:5000/apidocs/`.
3. Execute as operações abaixo na ordem, usando os IDs retornados pelos cadastros.
4. Não reinicie o servidor nem edite o código durante o roteiro: os dados são mantidos em memória.

**Atenção:** a sequência oficial abaixo foi executada pela Swagger UI sem reiniciar o servidor durante os testes. Uma verificação adicional automatizada por HTTP está registrada separadamente ao final do arquivo.

| Passo | Operação executada | Resultado esperado | Status e resultado observados | Resultado |
| --- | --- | --- | --- | --- |
| 1 | `GET /chamados` sem registros | HTTP 200 e `[]` | Executado pela Swagger UI na sequência atual; HTTP 200 e corpo `[]` (20:52) | Aprovado |
| 2 | `POST /chamados` para cadastrar dois chamados diferentes | HTTP 201 nos dois; IDs distintos e status `aberto` | Dois cadastros diferentes executados: HTTP 201, IDs 1 e 2, ambos com status `aberto` | Aprovado |
| 3 | `GET /chamados` | HTTP 200 e os dois registros | Executado pela Swagger UI na sequência atual; HTTP 200 e lista com os chamados distintos de IDs 1 e 2 | Aprovado |
| 4 | `GET /chamados/{id}` para cada cadastro | HTTP 200 e dados correspondentes | Na sequência atual, `GET /chamados/1` e `GET /chamados/2` retornaram HTTP 200 com os dados correspondentes | Aprovado |
| 5 | `PUT /chamados/{id}` no primeiro cadastro | HTTP 200, mesmo ID e campos atualizados | Executado pela Swagger UI: `PUT /chamados/1` retornou HTTP 200; ID preservado e campos atualizados | Aprovado |
| 6 | Consultar os dois IDs novamente | Primeiro atualizado e segundo preservado | Pela Swagger UI, `GET /chamados/1` retornou HTTP 200 com os campos atualizados e `GET /chamados/2` retornou HTTP 200 sem alterações | Aprovado |
| 7 | `DELETE /chamados/{id}` do primeiro cadastro | HTTP 204, sem corpo | Executado pela Swagger UI: `DELETE /chamados/1` retornou HTTP 204 sem corpo | Aprovado |
| 8 | Consultar o ID excluído | HTTP 404 e mensagem de não encontrado | Executado pela Swagger UI: `GET /chamados/1` retornou HTTP 404 e `{"mensagem":"Chamado não encontrado"}` | Aprovado |
| 9 | `GET /chamados` | HTTP 200 e somente o segundo chamado | Executado pela Swagger UI: HTTP 200 e somente o chamado ID 2 | Aprovado |
| 10 | `PUT` e `DELETE` usando ID inexistente | HTTP 404 nas duas operações; registros restantes preservados | Pela Swagger UI, `PUT /chamados/999` com corpo `{}` e `DELETE /chamados/999` retornaram HTTP 404; `GET /chamados` confirmou HTTP 200 e somente o ID 2 preservado | Aprovado |

## Verificação adicional da API via HTTP

Em 18/12/2026, executei novamente a sequência completa contra o servidor recém-iniciado usando um cliente HTTP automatizado (não pela interface Swagger). Os dez cenários passaram: lista inicial vazia (200); dois cadastros diferentes (201, IDs 1 e 2, ambos com status `aberto`); listagem e consultas (200); atualização do ID 1 (200, ID preservado e ID 2 inalterado); exclusão do ID 1 (204 sem corpo); consulta do excluído e operações em ID inexistente (404); lista final (200) contendo apenas o ID 2. Essa verificação confirma o comportamento da API, mas não substitui a execução manual pela Swagger UI exigida no enunciado.

## Corpos JSON para o roteiro

Cadastro 1:

```json
{
  "titulo": "Impressora sem conexão",
  "descricao": "A impressora do laboratório não aparece na rede.",
  "solicitante": "Ana",
  "prioridade": "media"
}
```

Cadastro 2:

```json
{
  "titulo": "Acesso ao sistema",
  "descricao": "Não consigo acessar o sistema acadêmico.",
  "solicitante": "Bruno",
  "prioridade": "alta"
}
```

Atualização do primeiro chamado (substitua o ID pelo retornado no cadastro):

```json
{
  "titulo": "Impressora do laboratório",
  "descricao": "A impressora voltou a aparecer, mas continua sem imprimir.",
  "solicitante": "Ana",
  "status": "em_atendimento",
  "prioridade": "alta"
}
```

## Testes automatizados

Os testes do repositório verificam os principais resultados HTTP, a preservação de IDs, a exclusão, o isolamento entre registros e os endpoints Swagger. Execute com `uv run python -m unittest discover -s tests -v`.

## Registro dos testes da Atividade 4 — SQLite

Em 18/12/2026, validei a versão persistida com um cliente HTTP local e a Swagger UI. Os IDs usados foram lidos das respostas do cadastro (nesta execução com banco temporário, a API retornou 1 e 2; não foram presumidos). Para os checkpoints de persistência, encerrei e iniciei novamente o processo da API mantendo o mesmo arquivo SQLite.

| Verificação | Resultado observado | Resultado |
| --- | --- | --- |
| Especificação e interface Swagger | `/apidocs/` e `/apispec_1.json` responderam HTTP 200; a descrição informa persistência SQLite. | Aprovado |
| Dois cadastros | Ambos retornaram HTTP 201 e `status: aberto`, com IDs diferentes retornados pela API. | Aprovado |
| Listagem e consultas | HTTP 200; a lista continha os dois registros e cada consulta individual retornou os dados correspondentes. | Aprovado |
| Atualização e isolamento | PUT do primeiro ID retornou HTTP 200, preservou o ID e os campos enviados; o segundo registro permaneceu inalterado. | Aprovado |
| Persistência após reiniciar depois do cadastro/atualização | Depois de reiniciar a API, GET dos dois IDs retornou HTTP 200; o primeiro manteve os dados atualizados e o segundo continuou sem alterações. | Aprovado |
| Exclusão e persistência após reiniciar | DELETE do primeiro ID retornou HTTP 204 sem corpo. Após reiniciar a API, GET desse ID retornou HTTP 404 com mensagem JSON; o segundo chamado continuou disponível. | Aprovado |
| IDs inexistentes | GET, PUT e DELETE de um ID ausente retornaram HTTP 404 com mensagem JSON. | Aprovado |
| Inicialização repetida com registro existente | O teste automatizado invocou `init-db` após cadastrar um chamado no banco temporário; o comando terminou com sucesso e o registro continuou disponível. | Aprovado |

Os testes automatizados da atividade 4 também foram executados com `uv run python -m unittest discover -s tests -v`: **9 testes passaram** (`OK`), incluindo persistência entre processos e execução repetida do comando `init-db`. O comando `uv run flask --app app init-db` também foi executado duas vezes consecutivas no banco local. O smoke test HTTP foi executado na instância isolada, sem acionar os botões “Try it out”; a interface Swagger foi aberta e a especificação conferida.
