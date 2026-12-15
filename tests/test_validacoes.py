import unittest
from privado.includes.validacoes import validar_pacote


def pacote_valido():
    return {
        "sessao_id": 7,
        "timestamp": "2026-12-15T10:30:01Z",
        "temperatura": 36.8,
        "fc": 82,
        "rmssd": 35.2,
        "emg_rms": 0.42,
        "fadiga_pct": 41.0,
        "zona": "limite",
        "alerta_ativo": False,
    }


class TestValidarPacote(unittest.TestCase):
    def test_pacote_valido(self):
        self.assertEqual(validar_pacote(pacote_valido()), [])

    def test_rejeita_json_que_nao_seja_objeto(self):
        self.assertTrue(validar_pacote([1, 2]))
        self.assertTrue(validar_pacote(None))

    def test_rejeita_campos_em_falta(self):
        dados = pacote_valido()
        del dados["fc"]
        self.assertTrue(validar_pacote(dados))

    def test_rejeita_booleano_como_sessao_id(self):
        dados = pacote_valido()
        dados["sessao_id"] = True
        self.assertTrue(validar_pacote(dados))

    def test_rejeita_fc_decimal(self):
        dados = pacote_valido()
        dados["fc"] = 82.5
        self.assertTrue(validar_pacote(dados))

    def test_rejeita_valores_nao_finitos(self):
        dados = pacote_valido()
        dados["rmssd"] = float("nan")
        self.assertTrue(validar_pacote(dados))

    def test_rejeita_fadiga_fora_da_escala(self):
        dados = pacote_valido()
        dados["fadiga_pct"] = 101
        self.assertTrue(validar_pacote(dados))

    def test_rejeita_alerta_com_tipo_incorreto(self):
        dados = pacote_valido()
        dados["alerta_ativo"] = "false"
        self.assertTrue(validar_pacote(dados))

    def test_rejeita_timestamp_invalido(self):
        dados = pacote_valido()
        dados["timestamp"] = "ontem"
        self.assertTrue(validar_pacote(dados))


if __name__ == "__main__":
    unittest.main()
