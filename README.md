# API de chamados de suporte

**Estudante:** Ilma Rodrigues Vieira Azevedo  
**Disciplina:** ADS0021 — Desenvolvimento da API REST

## Objetivo

API REST em Flask para cadastro e gerenciamento de chamados, com persistência em SQLite, documentação interativa Flasgger e testes automatizados.

## Requisitos

- Python 3.12 ou superior
- [uv](https://docs.astral.sh/uv/)

## Instalação

Clone o repositório, entre na pasta do projeto e sincronize as dependências travadas:

```bash
uv sync --locked
```

## Inicialização do banco

Crie a pasta `instance/` e a tabela a partir do schema versionado:

```bash
uv run flask --app app init-db
```

O comando é seguro para executar novamente: usa `CREATE TABLE IF NOT EXISTS` e não apaga registros existentes. O schema está em `schema.sql`; o banco local fica em `instance/chamados.db`, pasta ignorada pelo Git. A API também garante a criação da tabela ao iniciar.

## Iniciar a API

```bash
uv run flask --app app run --host=0.0.0.0 --port=5000
```

A API fica disponível em `http://localhost:5000`. Documentação Swagger UI: `http://localhost:5000/apidocs/`. Especificação: `http://localhost:5000/apispec_1.json`.

## Operações

| Método | Rota | Comportamento |
| --- | --- | --- |
| POST | `/chamados` | Cadastra chamado com status inicial `aberto`; retorna 201 e o chamado criado. |
| GET | `/chamados` | Lista os chamados; retorna `[]` quando não há registros. |
| GET | `/chamados/<id>` | Consulta pelo ID; retorna 404 JSON se não existir. |
| PUT | `/chamados/<id>` | Atualiza os campos e preserva o ID; retorna 404 JSON se não existir. |
| DELETE | `/chamados/<id>` | Exclui; retorna 204 sem corpo ou 404 JSON se não existir. |

Chamados contêm `id`, `titulo`, `descricao`, `solicitante`, `prioridade` e `status`. Consultas e alterações utilizam SQLite; os dados sobrevivem à reinicialização da API.

### Exemplo de cadastro — POST `/chamados`

```json
{
	"titulo": "Impressora sem conexão",
	"descricao": "A impressora do laboratório não aparece na rede.",
	"solicitante": "Ana",
	"prioridade": "media"
}
```

O servidor gera o ID e define o status inicial como `aberto`.

### Exemplo de atualização — PUT `/chamados/<id>`

Use o ID retornado pelo cadastro:

```json
{
	"titulo": "Impressora do laboratório",
	"descricao": "A impressora voltou a aparecer, mas continua sem imprimir.",
	"solicitante": "Ana",
	"prioridade": "alta",
	"status": "em_atendimento"
}
```

## Testes

Execute a suíte automatizada:

```bash
uv run python -m unittest discover -s tests -v
```

O roteiro e os resultados das atividades 3 e 4 estão em [TESTES.md](TESTES.md). A documentação complementar da implementação SQLite está em [TESTES-ATIVIDADE4.md](TESTES-ATIVIDADE4.md).





