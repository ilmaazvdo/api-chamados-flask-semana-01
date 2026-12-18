# Atividade 4 — CRUD persistido em SQLite

## Implementação

Os endpoints mantêm o contrato REST da atividade anterior, mas agora leem e gravam os chamados no SQLite. O banco padrão é `instance/chamados.db`; a pasta e a tabela são criadas automaticamente na inicialização. Como o banco é um arquivo local, os registros permanecem depois que o servidor é reiniciado. A biblioteca `sqlite3` faz parte da biblioteca padrão do Python, portanto não é necessário instalar dependência nova.

## Verificação automatizada

Execute a suíte com:

```bash
uv run python -m unittest discover -s tests -v
```

A suíte usa um banco temporário isolado e cobre as rotas CRUD, códigos HTTP, preservação do ID e de registros não relacionados, inicialização da tabela e leitura dos dados após uma nova conexão/inicialização do banco.

**Resultado observado:** em 18/12/2026, `uv run python -m unittest discover -s tests -v` executou 8 testes; todos passaram (`OK`). O teste `test_chamados_persistem_apos_reiniciar_processo` cria o chamado em um processo Python e consulta o mesmo ID em outro processo, confirmando persistência real após reinicialização.

## Verificação manual pela Swagger UI

1. Inicie o servidor: `uv run flask --app app run --host=0.0.0.0 --port=5000`.
2. Abra `http://localhost:5000/apidocs/`.
3. Cadastre um chamado com `POST /chamados` e anote o ID retornado.
4. Consulte-o com `GET /chamados/{chamado_id}` e confira os dados.
5. Pare e inicie novamente o servidor.
6. Consulte o mesmo ID outra vez. A resposta deve continuar sendo HTTP 200 com os mesmos dados, demonstrando persistência após reinicialização.
7. Complete os testes de atualização e exclusão na Swagger UI, se solicitados na folha da atividade.

**Status manual:** ainda não executei esse roteiro pela Swagger UI nesta etapa.

> O PDF da atividade 4 recebido nesta conversa só informa o título “CRUD persistido em SQLite”; não expõe o restante do enunciado ou critérios específicos. Este roteiro valida persistência e CRUD, mas deve ser ajustado caso a folha peça campos, organização de arquivos ou operações adicionais.
