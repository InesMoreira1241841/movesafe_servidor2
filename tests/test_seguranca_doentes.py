import unittest
from unittest.mock import patch

from app import app


class TestIsolamentoDoentes(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_profissional_nao_acede_a_doente_de_outro_profissional(self):

        # Simular um profissional autenticado.
        with self.client.session_transaction() as sessao:
            sessao["profissional_id"] = 1

        # Simular que a pesquisa não encontrou nenhum doente
        # pertencente ao profissional autenticado.
        with patch(
            "privado.doentes.executar",
            return_value=[]
        ):
            resposta = self.client.get("/doentes/999")

        self.assertEqual(resposta.status_code, 404)


    def test_profissional_nao_acede_a_sessao_de_outro_profissional(self):

        # Simular um profissional autenticado.
        with self.client.session_transaction() as sessao:
            sessao["profissional_id"] = 1

        # Simular que a pesquisa não encontrou nenhuma sessão
        # pertencente ao profissional autenticado.
        with patch(
            "privado.sessoes.executar",
            return_value=[]
        ):
            resposta = self.client.get("/sessoes/999")

        self.assertEqual(resposta.status_code, 404)

    def test_utilizador_nao_autenticado_nao_acede_a_doentes(self):
        resposta = self.client.get("/doentes")

        self.assertEqual(resposta.status_code, 302)

if __name__ == "__main__":
    unittest.main()