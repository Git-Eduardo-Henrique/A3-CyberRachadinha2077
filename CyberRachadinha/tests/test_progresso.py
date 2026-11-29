import json
import tempfile
import unittest
from pathlib import Path

from src.desafios import carregar_perguntas, corrigir_resposta
from src.loja import comprar
from src.persistencia import carregar_perfil, salvar_perfil, salvar_resultado


class ProgressoTests(unittest.TestCase):
    def test_banco_de_perguntas_tem_formato_valido(self):
        perguntas = carregar_perguntas()
        self.assertGreaterEqual(len(perguntas), 10)
        self.assertTrue(all(len(p["alternativas"]) >= 2 for p in perguntas))

    def test_resposta_certa_recompensa_e_errada_nao_custa(self):
        pergunta = {"resposta": 1, "explicacao": "É uma lista."}
        self.assertEqual(corrigir_resposta(pergunta, 1), (True, 10, "É uma lista."))
        self.assertEqual(corrigir_resposta(pergunta, 0), (False, 0, "É uma lista."))

    def test_loja_valida_saldo_e_limite(self):
        perfil = {"creditos": 20, "melhorias": {"turbo": 0}}
        ok, _ = comprar(perfil, "escudo")
        self.assertTrue(ok)
        self.assertEqual(perfil["creditos"], 5)
        ok, _ = comprar(perfil, "escudo")
        self.assertFalse(ok)
        self.assertEqual(perfil["creditos"], 5)

    def test_perfil_historico_e_resultado_persistem_em_json(self):
        with tempfile.TemporaryDirectory() as pasta:
            perfil_path = Path(pasta) / "perfil.json"
            perfil = carregar_perfil(perfil_path)
            perfil["creditos"] = 77
            salvar_perfil(perfil, perfil_path)
            registro = {"resultado": "vitoria", "pontuacao": 700, "tempo_jogador": 12.4}
            salvar_resultado(perfil, registro, perfil_path)
            perfil_salvo = json.loads(perfil_path.read_text(encoding="utf-8"))
            historico = json.loads((Path(pasta) / "historico.json").read_text(encoding="utf-8"))
            self.assertEqual(perfil_salvo["creditos"], 77)
            self.assertEqual(perfil_salvo["vitorias"], 1)
            self.assertEqual(historico, [registro])


if __name__ == "__main__":
    unittest.main()
