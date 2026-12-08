# API de chamados de suporte

**Estudante:** Ilma Rodrigues Vieira Azevedo  
**Disciplina:** ADS0021 — Desenvolvimento da API REST

## Objetivo

Projeto desenvolvido nas atividades da unidade para praticar a criação de uma API REST com Flask. Nesta etapa, a API oferece o CRUD de chamados em memória, documentação interativa com Flasgger e testes automatizados básicos.

## Requisitos

- Python 3.12 ou superior
- [uv](https://docs.astral.sh/uv/)

## Instalação

Na raiz do repositório, instale as dependências:

```bash
uv sync --locked
```

## Como executar

```bash
uv run flask --app app run --host=0.0.0.0 --port=5000
```

A API fica disponível em `http://localhost:5000`. No Codespaces, use a porta 5000 encaminhada pelo ambiente.

## Documentação interativa

- Swagger UI: `http://localhost:5000/apidocs/`
- Especificação Swagger 2.0: `http://localhost:5000/apispec_1.json`

A documentação inclui exemplos de requisição, campos obrigatórios e respostas previstas.

## Endpoints

| Método | Caminho | Descrição |
| --- | --- | --- |
| GET | `/` | Confere se a API está em funcionamento. |
| POST | `/chamados` | Cadastra chamado com título, descrição, solicitante e prioridade. O status inicial é `aberto`. |
| GET | `/chamados` | Lista os chamados cadastrados; sem registros, retorna `[]`. |
| GET | `/chamados/{chamado_id}` | Consulta um chamado por ID. |
| PUT | `/chamados/{chamado_id}` | Atualiza título, descrição, solicitante, status e prioridade, preservando o ID. |
| DELETE | `/chamados/{chamado_id}` | Exclui um chamado; retorna 204 sem corpo. |

Chamados inexistentes retornam 404 com `{"mensagem":"Chamado não encontrado"}`. Os dados ficam somente na memória do processo e são apagados ao reiniciar o servidor.

## Testes

Os cenários manuais solicitados pela atividade estão descritos em [`TESTES.md`](TESTES.md). Para executar também os testes automatizados:

```bash
uv run python -m unittest discover -s tests -v
```

