# Registro dos testes da Atividade 3

## Como executar o roteiro manual

1. Inicie o servidor recém-iniciado com `uv run flask --app app run --host=0.0.0.0 --port=5000`.
2. Abra `http://localhost:5000/apidocs/`.
3. Execute as operações abaixo na ordem, usando os IDs retornados pelos cadastros.
4. Não reinicie o servidor nem edite o código durante o roteiro: os dados são mantidos em memória.

**Atenção:** este registro é um roteiro pronto para preenchimento. Não foi possível executar a Swagger UI nesta sessão, portanto os resultados observados estão marcados como pendentes, em vez de serem apresentados como se tivessem sido verificados.

| Passo | Operação executada | Resultado esperado | Status e resultado observados | Resultado |
| --- | --- | --- | --- | --- |
| 1 | `GET /chamados` sem registros | HTTP 200 e `[]` | Pendente de execução manual | Pendente |
| 2 | `POST /chamados` para cadastrar dois chamados diferentes | HTTP 201 nos dois; IDs distintos e status `aberto` | Pendente de execução manual | Pendente |
| 3 | `GET /chamados` | HTTP 200 e os dois registros | Pendente de execução manual | Pendente |
| 4 | `GET /chamados/{id}` para cada cadastro | HTTP 200 e dados correspondentes | Pendente de execução manual | Pendente |
| 5 | `PUT /chamados/{id}` no primeiro cadastro | HTTP 200, mesmo ID e campos atualizados | Pendente de execução manual | Pendente |
| 6 | Consultar os dois IDs novamente | Primeiro atualizado e segundo preservado | Pendente de execução manual | Pendente |
| 7 | `DELETE /chamados/{id}` do primeiro cadastro | HTTP 204, sem corpo | Pendente de execução manual | Pendente |
| 8 | Consultar o ID excluído | HTTP 404 e mensagem de não encontrado | Pendente de execução manual | Pendente |
| 9 | `GET /chamados` | HTTP 200 e somente o segundo chamado | Pendente de execução manual | Pendente |
| 10 | `PUT` e `DELETE` usando ID inexistente | HTTP 404 nas duas operações; registros restantes preservados | Pendente de execução manual | Pendente |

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
