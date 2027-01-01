
import unittest

from privado.includes.validacoes import validar_login, validar_doente


class TestValidarLogin(unittest.TestCase):

    def test_login_valido(self):
        erros = validar_login("teste@movesafe.pt", "senha123")
        self.assertEqual(erros, [])

    def test_rejeita_email_invalido(self):
        erros = validar_login("email-invalido", "senha123")
        self.assertTrue(erros)

    def test_rejeita_email_demasiado_longo(self):
        email = "a" * 100 + "@teste.pt"
        erros = validar_login(email, "senha123")
        self.assertTrue(erros)

    def test_rejeita_palavra_passe_curta(self):
        erros = validar_login("teste@movesafe.pt", "123")
        self.assertTrue(erros)

    def test_rejeita_palavra_passe_demasiado_longa(self):
        erros = validar_login("teste@movesafe.pt", "a" * 256)
        self.assertTrue(erros)


class TestValidarDoente(unittest.TestCase):

    def dados_validos(self):
        return {
            "codigo_clinico": "MS-001",
            "idade": "35",
            "patologia": "Lesão muscular",
            "protocolo": "Reabilitação funcional"
        }

    def test_doente_valido(self):
        erros = validar_doente(self.dados_validos())
        self.assertEqual(erros, [])

    def test_rejeita_codigo_clinico_invalido(self):
        dados = self.dados_validos()
        dados["codigo_clinico"] = "ms 001"
        self.assertTrue(validar_doente(dados))

    def test_rejeita_idade_fora_dos_limites(self):
        dados = self.dados_validos()
        dados["idade"] = "121"
        self.assertTrue(validar_doente(dados))

    def test_rejeita_idade_nao_numerica(self):
        dados = self.dados_validos()
        dados["idade"] = "trinta"
        self.assertTrue(validar_doente(dados))

    def test_rejeita_patologia_vazia(self):
        dados = self.dados_validos()
        dados["patologia"] = ""
        self.assertTrue(validar_doente(dados))

    def test_rejeita_patologia_demasiado_longa(self):
        dados = self.dados_validos()
        dados["patologia"] = "a" * 151
        self.assertTrue(validar_doente(dados))

    def test_rejeita_protocolo_vazio(self):
        dados = self.dados_validos()
        dados["protocolo"] = ""
        self.assertTrue(validar_doente(dados))

    def test_rejeita_protocolo_demasiado_longo(self):
        dados = self.dados_validos()
        dados["protocolo"] = "a" * 201
        self.assertTrue(validar_doente(dados))


if __name__ == "__main__":
    unittest.main()
