# API de chamados de suporte

**Estudante:** Ilma Rodrigues Vieira Azevedo  
**Disciplina:** ADS0021 — Desenvolvimento da API REST

## Objetivo

Projeto desenvolvido nas atividades da unidade para praticar a criação de uma API REST com Flask. A API oferece CRUD de chamados com persistência em SQLite, documentação interativa com Flasgger e testes automatizados.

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

Chamados inexistentes retornam 404 com `{"mensagem":"Chamado não encontrado"}`. Os dados são armazenados no arquivo SQLite `instance/chamados.db` e permanecem disponíveis após reiniciar o servidor. A tabela é criada automaticamente na inicialização; o SQLite é integrado ao Python e não exige dependência adicional.

## Testes

O roteiro manual da atividade 3 está registrado em [`TESTES.md`](TESTES.md), e a verificação de persistência SQLite da atividade 4 está em [`TESTES-ATIVIDADE4.md`](TESTES-ATIVIDADE4.md). Para executar os testes automatizados:

```bash
uv run python -m unittest discover -s tests -v
```





