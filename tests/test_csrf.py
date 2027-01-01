
import unittest

from app import app


class TestProtecaoCSRF(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_login_disponivel_sem_autenticacao(self):
        resposta = self.client.get("/login")

        self.assertEqual(resposta.status_code, 200)

        with self.client.session_transaction() as sessao:
            self.assertIn("_csrf_token", sessao)

    def test_rejeita_post_sem_token_csrf(self):
        resposta = self.client.post(
            "/login",
            data={
                "email": "teste@movesafe.pt",
                "password": "qualquer"
            }
        )

        self.assertEqual(resposta.status_code, 400)

    def test_rejeita_post_com_token_csrf_incorreto(self):
        resposta = self.client.post(
            "/login",
            data={
                "_csrf_token": "token-incorreto",
                "email": "teste@movesafe.pt",
                "password": "qualquer"
            }
        )

        self.assertEqual(resposta.status_code, 400)


if __name__ == "__main__":
    unittest.main()
