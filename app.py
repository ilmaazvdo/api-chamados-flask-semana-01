import os
import sqlite3
from contextlib import contextmanager

from flask import Flask, jsonify, request
from flasgger import Swagger
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
# Codespaces serve the app behind a reverse proxy. Honor forwarded HTTPS/host
# headers so Swagger UI uses the externally accessible URL instead of HTTP.
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
app.config["SWAGGER"] = {
    "title": "API de chamados de suporte",
    "uiversion": 3,
}
Swagger(
    app,
    config={
        "headers": [],
        "specs": [
            {
                "endpoint": "apispec_1",
                "route": "/apispec_1.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/apidocs/",
    },
    template={
        "swagger": "2.0",
        "info": {
            "title": "API de chamados de suporte",
            "description": "API com persistência SQLite para cadastro e gerenciamento de chamados.",
            "version": "1.0.0",
        },
        "basePath": "/",
        "consumes": ["application/json"],
        "produces": ["application/json"],
    },
)

app.config.setdefault("DATABASE", os.path.join(app.instance_path, "chamados.db"))


@contextmanager
def conectar_banco():
    caminho_banco = app.config["DATABASE"]
    os.makedirs(os.path.dirname(os.path.abspath(caminho_banco)), exist_ok=True)
    conexao = sqlite3.connect(caminho_banco)
    conexao.row_factory = sqlite3.Row
    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()


def inicializar_banco():
    with conectar_banco() as conexao:
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS chamados (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                solicitante TEXT NOT NULL,
                status TEXT NOT NULL,
                prioridade TEXT NOT NULL
            )
            """
        )


def chamado_para_dict(registro):
    return dict(registro) if registro is not None else None


def encontrar_chamado(chamado_id):
    with conectar_banco() as conexao:
        registro = conexao.execute(
            "SELECT id, titulo, descricao, solicitante, status, prioridade "
            "FROM chamados WHERE id = ?",
            (chamado_id,),
        ).fetchone()
    return chamado_para_dict(registro)


def corpo_json(campos_obrigatorios):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return None, (jsonify({"mensagem": "O corpo deve ser um objeto JSON"}), 400)

    ausentes = [campo for campo in campos_obrigatorios if campo not in dados]
    if ausentes:
        return None, (
            jsonify({"mensagem": "Campos obrigatórios ausentes", "campos": ausentes}),
            400,
        )
    return dados, None


@app.get("/")
def index():
    """Exibe uma mensagem de funcionamento.
    ---
    tags:
      - Início
    responses:
      200:
        description: API em funcionamento.
        examples:
          application/json:
            mensagem: API de chamados em funcionamento
    """
    return jsonify({"mensagem": "API de chamados em funcionamento"}), 200


@app.post("/chamados")
def cadastrar_chamado():
    """Cadastra um chamado de suporte.
    ---
    tags:
      - Chamados
    consumes:
      - application/json
    parameters:
      - in: body
        name: chamado
        required: true
        description: Dados necessários para abrir um chamado.
        schema:
          type: object
          required:
            - titulo
            - descricao
            - solicitante
            - prioridade
          properties:
            titulo:
              type: string
              example: Impressora sem conexão
            descricao:
              type: string
              example: A impressora do laboratório não aparece na rede.
            solicitante:
              type: string
              example: Ana
            prioridade:
              type: string
              example: media
    responses:
      201:
        description: Chamado cadastrado e persistido no banco SQLite.
      400:
        description: Corpo JSON inválido ou campos obrigatórios ausentes.
    """
    dados, erro = corpo_json(["titulo", "descricao", "solicitante", "prioridade"])
    if erro:
        return erro

    with conectar_banco() as conexao:
        cursor = conexao.execute(
            "INSERT INTO chamados (titulo, descricao, solicitante, status, prioridade) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                dados["titulo"],
                dados["descricao"],
                dados["solicitante"],
                "aberto",
                dados["prioridade"],
            ),
        )
        chamado_id = cursor.lastrowid

    chamado = encontrar_chamado(chamado_id)
    return jsonify(chamado), 201


@app.get("/chamados")
def listar_chamados():
    """Lista todos os chamados cadastrados.
    ---
    tags:
      - Chamados
    responses:
      200:
        description: Lista chamados persistidos no SQLite. Sem registros, retorna um array vazio.
        schema:
          type: array
          items:
            type: object
            properties:
              id:
                type: integer
                example: 1
              titulo:
                type: string
                example: Impressora sem conexão
              descricao:
                type: string
                example: Não aparece na rede.
              solicitante:
                type: string
                example: Ana
              prioridade:
                type: string
                example: media
              status:
                type: string
                example: aberto
    """
    with conectar_banco() as conexao:
        registros = conexao.execute(
            "SELECT id, titulo, descricao, solicitante, status, prioridade "
            "FROM chamados ORDER BY id"
        ).fetchall()
    return jsonify([chamado_para_dict(registro) for registro in registros]), 200


@app.get("/chamados/<int:chamado_id>")
def consultar_chamado(chamado_id):
    """Consulta um chamado pelo identificador.
    ---
    tags:
      - Chamados
    parameters:
      - in: path
        name: chamado_id
        type: integer
        required: true
        description: Identificador do chamado.
    responses:
      200:
        description: Chamado encontrado.
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            titulo:
              type: string
              example: Impressora sem conexão
            descricao:
              type: string
              example: Não aparece na rede.
            solicitante:
              type: string
              example: Ana
            prioridade:
              type: string
              example: media
            status:
              type: string
              example: aberto
      404:
        description: Chamado não encontrado.
    """
    chamado = encontrar_chamado(chamado_id)
    if chamado is None:
        return jsonify({"mensagem": "Chamado não encontrado"}), 404
    return jsonify(chamado), 200


@app.put("/chamados/<int:chamado_id>")
def atualizar_chamado(chamado_id):
    """Atualiza os campos editáveis de um chamado existente.
    ---
    tags:
      - Chamados
    consumes:
      - application/json
    parameters:
      - in: path
        name: chamado_id
        type: integer
        required: true
        description: Identificador do chamado que será atualizado.
      - in: body
        name: chamado
        required: true
        description: Todos os campos editáveis do chamado.
        schema:
          type: object
          required:
            - titulo
            - descricao
            - solicitante
            - status
            - prioridade
          properties:
            titulo:
              type: string
              example: Impressora do laboratório
            descricao:
              type: string
              example: Impressora sem conexão com a rede.
            solicitante:
              type: string
              example: Ana
            status:
              type: string
              example: em_atendimento
            prioridade:
              type: string
              example: alta
    responses:
      200:
        description: Chamado atualizado no SQLite. O identificador é preservado.
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            titulo:
              type: string
              example: Impressora do laboratório
            descricao:
              type: string
              example: Impressora sem conexão com a rede.
            solicitante:
              type: string
              example: Ana
            prioridade:
              type: string
              example: alta
            status:
              type: string
              example: em_atendimento
      400:
        description: Corpo JSON inválido ou campos obrigatórios ausentes.
      404:
        description: Chamado não encontrado.
    """
    chamado = encontrar_chamado(chamado_id)
    if chamado is None:
        return jsonify({"mensagem": "Chamado não encontrado"}), 404

    campos = ["titulo", "descricao", "solicitante", "status", "prioridade"]
    dados, erro = corpo_json(campos)
    if erro:
        return erro

    with conectar_banco() as conexao:
        conexao.execute(
            """UPDATE chamados
               SET titulo = ?, descricao = ?, solicitante = ?, status = ?, prioridade = ?
               WHERE id = ?""",
            (
                dados["titulo"],
                dados["descricao"],
                dados["solicitante"],
                dados["status"],
                dados["prioridade"],
                chamado_id,
            ),
        )
    chamado = encontrar_chamado(chamado_id)
    return jsonify(chamado), 200


@app.delete("/chamados/<int:chamado_id>")
def excluir_chamado(chamado_id):
    """Exclui um chamado pelo identificador.
    ---
    tags:
      - Chamados
    parameters:
      - in: path
        name: chamado_id
        type: integer
        required: true
        description: Identificador do chamado que será excluído.
    responses:
      204:
        description: Chamado removido do SQLite. A resposta não contém corpo.
      404:
        description: Chamado não encontrado.
    """
    with conectar_banco() as conexao:
        cursor = conexao.execute("DELETE FROM chamados WHERE id = ?", (chamado_id,))
    if cursor.rowcount == 0:
        return jsonify({"mensagem": "Chamado não encontrado"}), 404
    return "", 204


with app.app_context():
    inicializar_banco()


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=5000)
