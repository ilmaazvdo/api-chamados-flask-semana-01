# Atividade 4 — CRUD persistido em SQLite

## Implementação

Os endpoints mantêm o contrato REST e leem e gravam os chamados no SQLite. O schema versionado está em `schema.sql`; o banco padrão é `instance/chamados.db`, e a pasta é criada automaticamente. A tabela pode ser inicializada explicitamente por `uv run flask --app app init-db`. Como o schema usa `CREATE TABLE IF NOT EXISTS`, repetir o comando não apaga registros. A biblioteca `sqlite3` faz parte da biblioteca padrão do Python, portanto não é necessário instalar dependência nova.

## Verificação automatizada

Execute a suíte com:

```bash
uv run python -m unittest discover -s tests -v
```

A suíte usa um banco temporário isolado e cobre as rotas CRUD, códigos HTTP, preservação do ID e de registros não relacionados, persistência entre processos e execução repetida do comando de inicialização.

**Resultado observado:** em 18/12/2026, `uv run python -m unittest discover -s tests -v` executou 9 testes; todos passaram (`OK`). O teste `test_chamados_persistem_apos_reiniciar_processo` cria o chamado em um processo Python e consulta o mesmo ID em outro processo, confirmando persistência após reinicialização.

## Verificação manual

1. Inicialize o banco com `uv run flask --app app init-db` e inicie o servidor: `uv run flask --app app run --host=0.0.0.0 --port=5000`.
2. Abra `http://localhost:5000/apidocs/`.
3. Cadastre um chamado com `POST /chamados` e anote o ID retornado.
4. Consulte-o com `GET /chamados/{chamado_id}` e confira os dados.
5. Pare e inicie novamente o servidor.
6. Consulte o mesmo ID outra vez. A resposta deve continuar sendo HTTP 200 com os mesmos dados, demonstrando persistência após reinicialização.
7. Atualize o chamado, reinicie a API e confira os novos dados; exclua-o, reinicie novamente e confira o 404. Confira também que outro chamado permanece inalterado e que GET, PUT e DELETE de um ID inexistente retornam 404.

**Resultado manual:** em 18/12/2026, abri a Swagger UI e conferi a especificação SQLite. Com um cliente HTTP e banco temporário, cadastrei dois chamados (IDs retornados 1 e 2), consultei e atualizei o primeiro (201 e 200), confirmei que o segundo não mudou e reiniciei o processo da API. Após o primeiro reinício, ambos continuaram disponíveis com os dados esperados. Excluí o primeiro (204 sem corpo), reiniciei novamente e confirmei que sua consulta retornou 404 com mensagem JSON, enquanto o segundo permaneceu disponível. GET, PUT e DELETE de outro ID ausente também retornaram 404. A interface Swagger foi aberta, mas as requisições de operação foram executadas pelo cliente HTTP, não pelos botões “Try it out”.

O registro detalhado do roteiro da atividade, incluindo a execução pela Swagger UI da atividade 3, está em `TESTES.md`.
