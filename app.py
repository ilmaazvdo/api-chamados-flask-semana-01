from flask import Flask, jsonify, request
from flasgger import Swagger

app = Flask(__name__)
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
            "description": "API em memória para cadastro e gerenciamento de chamados.",
            "version": "1.0.0",
        },
        "basePath": "/",
        "consumes": ["application/json"],
        "produces": ["application/json"],
    },
)

chamados = []


# Schema inline nas respostas para evitar referências externas no Swagger 2.0.
CHAMADO_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "integer", "example": 1},
        "titulo": {"type": "string", "example": "Impressora sem conexão"},
        "descricao": {"type": "string", "example": "Não aparece na rede."},
        "solicitante": {"type": "string", "example": "Ana"},
        "prioridade": {"type": "string", "example": "media"},
        "status": {"type": "string", "example": "aberto"},
    },
}


def encontrar_chamado(chamado_id):
    return next((chamado for chamado in chamados if chamado["id"] == chamado_id), None)


def proximo_id():
    return max((chamado["id"] for chamado in chamados), default=0) + 1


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
        description: Chamado cadastrado.
      400:
        description: Corpo JSON inválido ou campos obrigatórios ausentes.
    """
    dados, erro = corpo_json(["titulo", "descricao", "solicitante", "prioridade"])
    if erro:
        return erro

    chamado = {
        "id": proximo_id(),
        "titulo": dados["titulo"],
        "descricao": dados["descricao"],
        "solicitante": dados["solicitante"],
        "prioridade": dados["prioridade"],
        "status": "aberto",
    }
    chamados.append(chamado)
    return jsonify(chamado), 201


@app.get("/chamados")
def listar_chamados():
    """Lista todos os chamados cadastrados.
    ---
    tags:
      - Chamados
    responses:
      200:
        description: Lista de chamados. Retorna um array vazio quando não há registros.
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
    return jsonify(chamados), 200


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
        description: Chamado atualizado. O identificador é preservado.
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

    for campo in campos:
        chamado[campo] = dados[campo]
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
        description: Chamado removido. A resposta não contém corpo.
      404:
        description: Chamado não encontrado.
    """
    chamado = encontrar_chamado(chamado_id)
    if chamado is None:
        return jsonify({"mensagem": "Chamado não encontrado"}), 404
    chamados.remove(chamado)
    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
