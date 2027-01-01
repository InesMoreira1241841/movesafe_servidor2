import unittest
from unittest.mock import patch

from app import app


class TestOperacoesSessoes(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_nao_permite_sessao_para_doente_arquivado(self):

        # Simular um profissional autenticado e um token CSRF válido.
        with self.client.session_transaction() as sessao:
            sessao["profissional_id"] = 1
            sessao["_csrf_token"] = "token-teste"

        # Simular que o doente existe, mas está arquivado.
        with patch(
            "privado.sessoes._buscar_doente",
            return_value={"arquivado": True}
        ), patch(
            "privado.sessoes.executar"
        ) as executar_mock:

            resposta = self.client.post(
                "/doentes/999/sessoes/nova",
                data={"_csrf_token": "token-teste"}
            )

        self.assertEqual(resposta.status_code, 302)
        executar_mock.assert_not_called()

    def test_nao_permite_duas_sessoes_ativas_para_o_mesmo_doente(self):

        # Simular um profissional autenticado e um token CSRF válido.
        with self.client.session_transaction() as sessao:
            sessao["profissional_id"] = 1
            sessao["_csrf_token"] = "token-teste"

        # Simular um doente ativo e uma sessão já em curso.
        with patch(
            "privado.sessoes._buscar_doente",
            return_value={"arquivado": False}
        ), patch(
            "privado.sessoes.executar",
            return_value=[{"id": 123}]
        ) as executar_mock:

            resposta = self.client.post(
                "/doentes/999/sessoes/nova",
                data={"_csrf_token": "token-teste"}
            )

        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/sessoes/123", resposta.location)
        executar_mock.assert_called_once()

    def test_nao_permite_terminar_sessao_ja_terminada(self):

        # Simular um profissional autenticado e um token CSRF válido.
        with self.client.session_transaction() as sessao:
            sessao["profissional_id"] = 1
            sessao["_csrf_token"] = "token-teste"

        # Simular uma sessão que já está terminada.
        with patch(
            "privado.sessoes._buscar_sessao",
            return_value={
                "estado": "terminada",
                "doente_id": 999
            }
        ), patch(
            "privado.sessoes.executar"
        ) as executar_mock:

            resposta = self.client.post(
                "/sessoes/123/terminar",
                data={"_csrf_token": "token-teste"}
            )

        self.assertEqual(resposta.status_code, 302)
        executar_mock.assert_not_called()

if __name__ == "__main__":
    unittest.main()