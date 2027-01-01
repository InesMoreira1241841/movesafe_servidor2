import unittest
from unittest.mock import patch

from app import app


class TestRececaoTelemetria(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_rejeita_pedido_sem_chave_api(self):

        # Simular uma chave API configurada no servidor.
        with patch("privado.api.CHAVE", "chave-teste"), patch(
            "privado.api.psycopg2.connect"
        ) as conectar_mock:

            resposta = self.client.post(
                "/api/dados",
                json={}
            )

        self.assertEqual(resposta.status_code, 401)
        conectar_mock.assert_not_called()

    def test_rejeita_pedido_com_chave_api_incorreta(self):

        # Simular uma chave API configurada no servidor.
        with patch("privado.api.CHAVE", "chave-teste"), patch(
            "privado.api.psycopg2.connect"
        ) as conectar_mock:

            resposta = self.client.post(
                "/api/dados",
                json={},
                headers={"X-API-Key": "chave-incorreta"}
            )

        self.assertEqual(resposta.status_code, 401)
        conectar_mock.assert_not_called()

    def test_rejeita_pacote_de_telemetria_invalido(self):

        # Simular uma chave API válida.
        with patch("privado.api.CHAVE", "chave-teste"), patch(
            "privado.api.psycopg2.connect"
        ) as conectar_mock:

            resposta = self.client.post(
                "/api/dados",
                json={},
                headers={"X-API-Key": "chave-teste"}
            )

        self.assertEqual(resposta.status_code, 400)
        conectar_mock.assert_not_called()

    def test_rejeita_pedido_sem_json(self):

        # Simular uma chave API válida.
        with patch("privado.api.CHAVE", "chave-teste"), patch(
            "privado.api.psycopg2.connect"
        ) as conectar_mock:

            resposta = self.client.post(
                "/api/dados",
                data="dados sem formato JSON",
                content_type="text/plain",
                headers={"X-API-Key": "chave-teste"}
            )

        self.assertEqual(resposta.status_code, 400)
        conectar_mock.assert_not_called()

    def test_recebe_pacote_de_telemetria_valido(self):

        # Simular uma chave API válida e uma ligação à base de dados.
        with patch("privado.api.CHAVE", "chave-teste"), patch(
            "privado.api.DATABASE_URL", "postgresql://teste"
        ), patch("privado.api.psycopg2.connect") as conectar_mock:

            # Simular a ligação e os respetivos cursores.
            con_mock = conectar_mock.return_value
            cursor_mock = con_mock.cursor.return_value.__enter__.return_value

            # Simular uma sessão ativa e a ausência de alertas anteriores.
            cursor_mock.fetchone.side_effect = [
                {"estado": "ativa"},
                None,
                {"id": 123}
            ]

            resposta = self.client.post(
                "/api/dados",
                json={
                    "sessao_id": 1,
                    "timestamp": "2027-01-01T18:00:00Z",
                    "temperatura": 36.5,
                    "fc": 80,
                    "rmssd": 45.0,
                    "emg_rms": 120.0,
                    "fadiga_pct": 20.0,
                    "zona": "segura",
                    "alerta_ativo": False
                },
                headers={"X-API-Key": "chave-teste"}
            )

        self.assertEqual(resposta.status_code, 201)
        self.assertTrue(resposta.get_json()["ok"])
        self.assertEqual(resposta.get_json()["registo_id"], 123)
        conectar_mock.assert_called_once()

    def test_rejeita_sessao_inexistente(self):

        # Simular uma chave API válida e uma ligação à base de dados.
        with patch("privado.api.CHAVE", "chave-teste"), patch(
            "privado.api.DATABASE_URL", "postgresql://teste"
        ), patch("privado.api.psycopg2.connect") as conectar_mock:

            con_mock = conectar_mock.return_value
            cursor_mock = con_mock.cursor.return_value.__enter__.return_value

            # Simular que a sessão não existe.
            cursor_mock.fetchone.return_value = None

            resposta = self.client.post(
                "/api/dados",
                json={
                    "sessao_id": 999,
                    "timestamp": "2027-01-01T18:00:00Z",
                    "temperatura": 36.5,
                    "fc": 80,
                    "rmssd": 45.0,
                    "emg_rms": 120.0,
                    "fadiga_pct": 20.0,
                    "zona": "segura",
                    "alerta_ativo": False
                },
                headers={"X-API-Key": "chave-teste"}
            )

        self.assertEqual(resposta.status_code, 404)
        self.assertEqual(resposta.get_json()["erro"], "sessão inexistente")

    def test_rejeita_sessao_terminada(self):

        # Simular uma chave API válida e uma ligação à base de dados.
        with patch("privado.api.CHAVE", "chave-teste"), patch(
            "privado.api.DATABASE_URL", "postgresql://teste"
        ), patch("privado.api.psycopg2.connect") as conectar_mock:

            con_mock = conectar_mock.return_value
            cursor_mock = con_mock.cursor.return_value.__enter__.return_value

            # Simular que a sessão existe, mas já está terminada.
            cursor_mock.fetchone.return_value = {"estado": "terminada"}

            resposta = self.client.post(
                "/api/dados",
                json={
                    "sessao_id": 1,
                    "timestamp": "2027-01-01T18:00:00Z",
                    "temperatura": 36.5,
                    "fc": 80,
                    "rmssd": 45.0,
                    "emg_rms": 120.0,
                    "fadiga_pct": 20.0,
                    "zona": "segura",
                    "alerta_ativo": False
                },
                headers={"X-API-Key": "chave-teste"}
            )

        self.assertEqual(resposta.status_code, 409)
    def test_cria_alerta_quando_e_ativado_pela_primeira_vez(self):

        # Simular uma chave API válida e uma ligação à base de dados.
        with patch("privado.api.CHAVE", "chave-teste"), patch(
            "privado.api.DATABASE_URL", "postgresql://teste"
        ), patch("privado.api.psycopg2.connect") as conectar_mock:

            con_mock = conectar_mock.return_value
            cursor_mock = con_mock.cursor.return_value.__enter__.return_value

            # Simular uma sessão ativa, sem alerta anterior, e um registo criado.
            cursor_mock.fetchone.side_effect = [
                {"estado": "ativa"},
                None,
                {"id": 123}
            ]

            resposta = self.client.post(
                "/api/dados",
                json={
                    "sessao_id": 1,
                    "timestamp": "2027-01-01T18:00:00Z",
                    "temperatura": 38.0,
                    "fc": 150,
                    "rmssd": 20.0,
                    "emg_rms": 500.0,
                    "fadiga_pct": 85.0,
                    "zona": "sobrecarga",
                    "alerta_ativo": True
                },
                headers={"X-API-Key": "chave-teste"}
            )

        self.assertEqual(resposta.status_code, 201)

        # Confirmar que foi executada a instrução de criação do alerta.
        comandos_sql = [
            chamada.args[0]
            for chamada in cursor_mock.execute.call_args_list
        ]

        self.assertTrue(
            any("INSERT INTO alertas" in comando for comando in comandos_sql)
        )

    def test_nao_cria_alerta_duplicado(self):

        # Simular uma chave API válida e uma ligação à base de dados.
        with patch("privado.api.CHAVE", "chave-teste"), patch(
            "privado.api.DATABASE_URL", "postgresql://teste"
        ), patch("privado.api.psycopg2.connect") as conectar_mock:

            con_mock = conectar_mock.return_value
            cursor_mock = con_mock.cursor.return_value.__enter__.return_value

            # Simular uma sessão ativa e um alerta que já estava ativo.
            cursor_mock.fetchone.side_effect = [
                {"estado": "ativa"},
                {"alerta_ativo": True},
                {"id": 124}
            ]

            resposta = self.client.post(
                "/api/dados",
                json={
                    "sessao_id": 1,
                    "timestamp": "2027-01-01T18:01:00Z",
                    "temperatura": 38.0,
                    "fc": 150,
                    "rmssd": 20.0,
                    "emg_rms": 500.0,
                    "fadiga_pct": 85.0,
                    "zona": "sobrecarga",
                    "alerta_ativo": True
                },
                headers={"X-API-Key": "chave-teste"}
            )

        self.assertEqual(resposta.status_code, 201)

        comandos_sql = [
            chamada.args[0]
            for chamada in cursor_mock.execute.call_args_list
        ]

        self.assertFalse(
            any("INSERT INTO alertas" in comando for comando in comandos_sql)
        )

    def test_cria_novo_alerta_apos_desativacao(self):

        # Simular uma chave API válida e uma ligação à base de dados.
        with patch("privado.api.CHAVE", "chave-teste"), patch(
            "privado.api.DATABASE_URL", "postgresql://teste"
        ), patch("privado.api.psycopg2.connect") as conectar_mock:

            con_mock = conectar_mock.return_value
            cursor_mock = con_mock.cursor.return_value.__enter__.return_value

            # Simular uma sessão ativa, alerta anterior desativado e novo registo.
            cursor_mock.fetchone.side_effect = [
                {"estado": "ativa"},
                {"alerta_ativo": False},
                {"id": 125}
            ]

            resposta = self.client.post(
                "/api/dados",
                json={
                    "sessao_id": 1,
                    "timestamp": "2027-01-01T18:02:00Z",
                    "temperatura": 38.0,
                    "fc": 150,
                    "rmssd": 20.0,
                    "emg_rms": 500.0,
                    "fadiga_pct": 85.0,
                    "zona": "sobrecarga",
                    "alerta_ativo": True
                },
                headers={"X-API-Key": "chave-teste"}
            )

        self.assertEqual(resposta.status_code, 201)

        comandos_sql = [
            chamada.args[0]
            for chamada in cursor_mock.execute.call_args_list
        ]

        self.assertTrue(
            any("INSERT INTO alertas" in comando for comando in comandos_sql)
        )
        
if __name__ == "__main__":
    unittest.main()