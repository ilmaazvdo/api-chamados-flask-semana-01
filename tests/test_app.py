import json
import os
import subprocess
import sys
import tempfile
import unittest

from app import app, inicializar_banco


class ChamadosApiTestCase(unittest.TestCase):
    def setUp(self):
        self.diretorio_temporario = tempfile.TemporaryDirectory()
        self.banco_anterior = app.config["DATABASE"]
        app.config["DATABASE"] = os.path.join(self.diretorio_temporario.name, "teste.db")
        inicializar_banco()
        self.client = app.test_client()

    def tearDown(self):
        app.config["DATABASE"] = self.banco_anterior
        self.diretorio_temporario.cleanup()

    def criar_chamado(self, titulo="Chamado de teste"):
        return self.client.post(
            "/chamados",
            json={
                "titulo": titulo,
                "descricao": "Descrição de teste",
                "solicitante": "Estudante",
                "prioridade": "media",
            },
        )

    def test_rota_inicial_retorna_json(self):
        resposta = self.client.get("/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.get_json(), {"mensagem": "API de chamados em funcionamento"})
        self.assertIn("application/json", resposta.content_type)

    def test_lista_vazia(self):
        resposta = self.client.get("/chamados")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.get_json(), [])

    def test_comando_init_db_preserva_chamados_existentes(self):
        chamado = self.criar_chamado().get_json()

        resultado = app.test_cli_runner().invoke(args=["init-db"])

        self.assertEqual(resultado.exit_code, 0)
        self.assertEqual(
            self.client.get(f"/chamados/{chamado['id']}").get_json(), chamado
        )

    def test_cadastro_consulta_e_listagem(self):
        primeiro = self.criar_chamado()
        segundo = self.criar_chamado("Outro chamado")
        self.assertEqual(primeiro.status_code, 201)
        self.assertEqual(segundo.status_code, 201)
        self.assertNotEqual(primeiro.get_json()["id"], segundo.get_json()["id"])
        self.assertEqual(primeiro.get_json()["status"], "aberto")
        self.assertEqual(self.client.get("/chamados").get_json(), [primeiro.get_json(), segundo.get_json()])
        self.assertEqual(
            self.client.get(f"/chamados/{primeiro.get_json()['id']}").get_json(),
            primeiro.get_json(),
        )

    def test_chamados_persistem_apos_reiniciar_processo(self):
        script = """
import json
import os
from app import app, inicializar_banco

app.config['DATABASE'] = os.environ['TEST_DATABASE']
inicializar_banco()
cliente = app.test_client()
if os.environ['TEST_ACTION'] == 'criar':
    resposta = cliente.post('/chamados', json={
        'titulo': 'Chamado persistente',
        'descricao': 'Deve continuar disponível após reiniciar.',
        'solicitante': 'Teste',
        'prioridade': 'alta',
    })
    print(json.dumps(resposta.get_json()))
else:
    resposta = cliente.get('/chamados/' + os.environ['TEST_ID'])
    print(json.dumps({'status': resposta.status_code, 'chamado': resposta.get_json()}))
"""
        ambiente = os.environ.copy()
        ambiente["TEST_DATABASE"] = app.config["DATABASE"]
        ambiente["TEST_ACTION"] = "criar"
        diretorio_projeto = os.path.dirname(os.path.dirname(__file__))
        criado = json.loads(
            subprocess.check_output(
                [sys.executable, "-c", script],
                cwd=diretorio_projeto,
                env=ambiente,
                text=True,
            )
        )

        ambiente["TEST_ACTION"] = "consultar"
        ambiente["TEST_ID"] = str(criado["id"])
        resultado = json.loads(
            subprocess.check_output(
                [sys.executable, "-c", script],
                cwd=diretorio_projeto,
                env=ambiente,
                text=True,
            )
        )

        self.assertEqual(criado["status"], "aberto")
        self.assertEqual(resultado, {"status": 200, "chamado": criado})

    def test_atualizacao_preserva_id_e_nao_altera_outro_registro(self):
        primeiro = self.criar_chamado().get_json()
        segundo = self.criar_chamado("Chamado preservado").get_json()
        alteracoes = {
            "titulo": "Título atualizado",
            "descricao": "Descrição atualizada",
            "solicitante": "Ana",
            "status": "em_atendimento",
            "prioridade": "alta",
        }
        resposta = self.client.put(f"/chamados/{primeiro['id']}", json=alteracoes)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.get_json(), {"id": primeiro["id"], **alteracoes})
        self.assertEqual(self.client.get(f"/chamados/{segundo['id']}").get_json(), segundo)

    def test_exclusao_sem_corpo_e_ids_inexistentes(self):
        chamado = self.criar_chamado().get_json()
        resposta = self.client.delete(f"/chamados/{chamado['id']}")
        self.assertEqual(resposta.status_code, 204)
        self.assertEqual(resposta.data, b"")
        self.assertEqual(self.client.get(f"/chamados/{chamado['id']}").status_code, 404)
        self.assertEqual(self.client.put("/chamados/999", json={}).status_code, 404)
        self.assertEqual(self.client.delete("/chamados/999").status_code, 404)

    def test_documentacao_swagger_disponivel(self):
        self.assertEqual(self.client.get("/apidocs/").status_code, 200)
        especificacao = self.client.get("/apispec_1.json")
        self.assertEqual(especificacao.status_code, 200)
        caminhos = especificacao.get_json()["paths"]
        self.assertIn("/", caminhos)
        self.assertIn("/chamados", caminhos)
        self.assertIn("/chamados/{chamado_id}", caminhos)
        self.assertIn("put", caminhos["/chamados/{chamado_id}"])
        self.assertIn("delete", caminhos["/chamados/{chamado_id}"])

    def test_corpo_invalido_retorna_400(self):
        resposta = self.client.post("/chamados", json={"titulo": "Incompleto"})
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("campos", resposta.get_json())


if __name__ == "__main__":
    unittest.main()
