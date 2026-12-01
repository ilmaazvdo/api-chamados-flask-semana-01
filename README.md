# API de Chamados com Flask

**Estudante:** Ilma Rodrigues Vieira Azevedo

## Objetivo

Projeto da atividade 2 da disciplina ADS0021. A API permite cadastrar chamados de suporte, listar os chamados cadastrados e consultar um chamado pelo identificador. Os dados ficam em memória e são perdidos quando o servidor é reiniciado.

## Pré-requisitos

- Python 3.12 ou superior
- `uv` instalado

## Instalar as dependências

Na raiz do projeto, execute:

```bash
uv sync --locked
```

## Executar a aplicação

```bash
uv run flask --app app run --host=0.0.0.0 --port=5000
```

## Endpoints

### `GET /`

Retorna a mensagem de funcionamento da API:

```json
{
  "mensagem": "API de chamados em funcionamento"
}
```

### `POST /chamados`

Cadastra um chamado. Exemplo de corpo da requisição:

```json
{
  "titulo": "Impressora sem conexão",
  "descricao": "A impressora do laboratório não aparece na rede.",
  "solicitante": "Ana",
  "prioridade": "media"
}
```

A resposta tem status `201` e inclui os campos enviados, um `id` inteiro e o status inicial `aberto`.

### `GET /chamados`

Retorna todos os chamados em um array JSON. Se ainda não houver chamados, retorna `[]`.

### `GET /chamados/{id}`

Retorna os dados do chamado correspondente ao identificador. Se o chamado não existir, retorna status `404` e:

```json
{
  "mensagem": "Chamado não encontrado"
}
```

## Testar pelo terminal

Com a aplicação em execução, cadastre um chamado usando `curl`:

```bash
curl -i -X POST http://localhost:5000/chamados \
  -H "Content-Type: application/json" \
  -d '{"titulo":"Impressora sem conexão","descricao":"A impressora do laboratório não aparece na rede.","solicitante":"Ana","prioridade":"media"}'
```

Depois, consulte a lista e o chamado usando o `id` retornado no cadastro:

```bash
curl -i http://localhost:5000/chamados
curl -i http://localhost:5000/chamados/1
```

A pasta `.venv/` e os arquivos `__pycache__/` estão no `.gitignore` e não devem ser enviados ao GitHub.
