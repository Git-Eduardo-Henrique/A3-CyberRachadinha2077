import random
import unittest

from src.partida import Jogo, META_M
from src.robos import PERSONAGENS


class CorridaTests(unittest.TestCase):
    def test_existem_apenas_os_dois_personagens_solicitados(self):
        self.assertEqual(set(PERSONAGENS), {"luladroid", "bolsotron"})

    def test_selecao_invalida_e_rejeitada(self):
        with self.assertRaises(ValueError):
            Jogo("personagem-extra")

    def test_movimento_avanca_sem_exceder_dt_maximo(self):
        jogo = Jogo(rng=random.Random(4))
        jogo.atualizar(1.0, acelerando=True)
        self.assertGreater(jogo.jogador.distancia_m, 0)
        self.assertLess(jogo.tempo, 0.11)

    def test_nitro_so_pode_ser_consumido_o_numero_de_vezes_comprado(self):
        jogo = Jogo(melhorias={"nitro": 1}, rng=random.Random(4))
        self.assertTrue(jogo.ativar_nitro())
        self.assertEqual(jogo.jogador.nitro_restante, 1)
        self.assertTrue(jogo.ativar_nitro())
        self.assertFalse(jogo.ativar_nitro())

    def test_pausa_interrompe_o_relogio_e_pode_ser_retomada(self):
        jogo = Jogo(rng=random.Random(4))
        jogo.alternar_pausa()
        self.assertIsNone(jogo.atualizar(0.1, True))
        self.assertEqual(jogo.tempo, 0)
        jogo.alternar_pausa()
        jogo.atualizar(0.1, True)
        self.assertGreater(jogo.tempo, 0)

    def test_evento_pendente_para_corrida_ate_escolha(self):
        jogo = Jogo(melhorias={"escudos": 1}, rng=random.Random(2))
        for _ in range(1500):
            evento = jogo.atualizar(0.1, acelerando=True)
            if evento:
                tempo = jogo.tempo
                distancia = jogo.jogador.distancia_m
                self.assertIsNone(jogo.atualizar(0.1, True))
                self.assertEqual(jogo.tempo, tempo)
                self.assertEqual(jogo.jogador.distancia_m, distancia)
                self.assertIn("Escudo ativado", jogo.resolver_evento("escudo"))
                break
        else:
            self.fail("A corrida não encontrou um evento esperado.")

    def test_corrida_completa_tem_resultado_e_pontuacao(self):
        jogo = Jogo(melhorias={"escudos": 5, "nitro": 1}, rng=random.Random(9))
        for _ in range(2000):
            if jogo.evento_pendente:
                jogo.resolver_evento("escudo")
            else:
                jogo.atualizar(0.1, acelerando=True)
            if jogo.finalizada:
                break
        self.assertTrue(jogo.finalizada)
        self.assertIn(jogo.resultado, {"vitoria", "derrota", "empate"})
        self.assertGreaterEqual(jogo.pontuacao, 100)
        self.assertEqual(jogo.jogador.distancia_m, META_M)

    def test_classifica_vitoria_derrota_e_fotofinish(self):
        jogo = Jogo(rng=random.Random(4))
        jogo.finalizada = True
        jogo.jogador.tempo_chegada = 12.0
        jogo.cpu.tempo_chegada = 12.004
        self.assertEqual(jogo.resultado, "empate")
        jogo.cpu.tempo_chegada = 12.01
        self.assertEqual(jogo.resultado, "vitoria")
        jogo.jogador.tempo_chegada = 12.02
        self.assertEqual(jogo.resultado, "derrota")


if __name__ == "__main__":
    unittest.main()
