import _caminho  # noqa: F401
import random
import unittest

from src import corrida, eventos, pistas
from src.pistas import Obstaculo


def nova(pista="sao_paulo", pid="luladroid", **kw):
    kw.setdefault("rng", random.Random(5))
    return corrida.Corrida(pista, pid, **kw)


def avancar(c, segundos, passo=0.02):
    for _ in range(int(round(segundos / passo))):
        c.atualizar(passo)


def ir_para_largada(c):
    while c.estado == "contagem":
        c.atualizar(0.05)


def limpar_pista(c):
    c.obstaculos = []


class TestLargada(unittest.TestCase):
    def test_contagem_3_2_1_go(self):
        c = nova()
        self.assertEqual(c.numero_contagem(), "3")
        avancar(c, 1.05)
        self.assertEqual(c.numero_contagem(), "2")
        avancar(c, 1.0)
        self.assertEqual(c.numero_contagem(), "1")
        avancar(c, 1.0)
        self.assertEqual(c.estado, "correndo")
        self.assertEqual(c.numero_contagem(), "GO!")
        avancar(c, 1.0)
        self.assertIsNone(c.numero_contagem())

    def test_largada_falsa_gera_penalidade(self):
        c = nova()
        c.acelerar(True)
        ir_para_largada(c)
        self.assertTrue(c.jogador.largada_falsa)
        self.assertGreater(c.jogador.stun_t, 0.5)
        c.atualizar(0.05)
        self.assertLess(c.jogador.velocidade, 1.0)

    def test_largada_correta_nao_penaliza(self):
        c = nova()
        ir_para_largada(c)
        c.acelerar(True)
        c.atualizar(0.1)
        self.assertFalse(c.jogador.largada_falsa)
        self.assertGreater(c.jogador.velocidade, 0)


class TestFisica(unittest.TestCase):
    def setUp(self):
        self.c = nova()
        limpar_pista(self.c)
        ir_para_largada(self.c)

    def test_acelerar_aumenta_velocidade_e_distancia(self):
        self.c.acelerar(True)
        for _ in range(30):
            self.c.atualizar(0.033)
        self.assertGreater(self.c.jogador.velocidade, 12)
        self.assertGreater(self.c.jogador.distancia, 5)

    def test_soltar_desacelera(self):
        self.c.acelerar(True)
        for _ in range(60):
            self.c.atualizar(0.033)
        v = self.c.jogador.velocidade
        self.c.acelerar(False)
        for _ in range(10):
            self.c.atualizar(0.033)
        self.assertLess(self.c.jogador.velocidade, v)

    def test_velocidade_nao_ultrapassa_maxima(self):
        self.c.acelerar(True)
        for _ in range(900):
            self.c.atualizar(0.033)
            if self.c.estado == "encerrada":
                break
        j = self.c.jogador
        self.assertLessEqual(j.velocidade, j.vmax * 1.001)

    def test_dt_gigante_nao_teleporta(self):
        self.c.acelerar(True)
        self.c.atualizar(10.0)  # limitado a DT_MAXIMO
        self.assertLess(self.c.jogador.distancia, 5)

    def test_faixa_limitada_a_0_e_2(self):
        for _ in range(5):
            self.c.mudar_faixa(-1)
        self.assertEqual(self.c.jogador.faixa_alvo, 0)
        for _ in range(5):
            self.c.mudar_faixa(1)
        self.assertEqual(self.c.jogador.faixa_alvo, 2)

    def test_faixa_move_suavemente(self):
        self.c.mudar_faixa(1)
        self.c.atualizar(0.02)
        self.assertGreater(self.c.jogador.faixa, 1.0)
        self.assertLess(self.c.jogador.faixa, 2.0)
        for _ in range(20):
            self.c.atualizar(0.033)
        self.assertEqual(self.c.jogador.faixa, 2.0)

    def test_pausa_congela(self):
        self.c.acelerar(True)
        self.c.atualizar(0.1)
        self.c.pausar(True)
        d = self.c.jogador.distancia
        self.c.atualizar(0.1)
        self.assertEqual(self.c.jogador.distancia, d)
        self.c.pausar(False)
        self.c.atualizar(0.1)
        self.assertGreater(self.c.jogador.distancia, d)


class TestNitroTurbo(unittest.TestCase):
    def test_nitro_gratis_uma_vez(self):
        c = nova(); limpar_pista(c); ir_para_largada(c)
        self.assertTrue(c.usar_nitro())
        self.assertFalse(c.usar_nitro())   # já ativo e sem cargas
        c.atualizar(0.05)
        self.assertEqual(c.jogador.nitro_cargas, 0)

    def test_nitro_nao_funciona_na_contagem(self):
        c = nova()
        self.assertFalse(c.usar_nitro())

    def test_nitro_deixa_mais_rapido(self):
        def dist(com_nitro):
            c = nova(); limpar_pista(c); ir_para_largada(c)
            c.acelerar(True)
            if com_nitro:
                c.usar_nitro()
            for _ in range(60):
                c.atualizar(0.033)
            return c.jogador.distancia
        self.assertGreater(dist(True), dist(False))

    def test_turbo_do_inventario(self):
        c = nova(inventario={"turbo": 2, "nitro": 1}); limpar_pista(c); ir_para_largada(c)
        self.assertEqual(c.jogador.turbo_cargas, 2)
        self.assertEqual(c.jogador.nitro_cargas, 2)
        self.assertTrue(c.usar_turbo())
        self.assertFalse(c.usar_turbo())  # já ativo
        self.assertEqual(c.jogador.turbo_cargas, 1)

    def test_sem_turbo_nao_usa(self):
        c = nova(); ir_para_largada(c)
        self.assertFalse(c.usar_turbo())


class TestObstaculos(unittest.TestCase):
    def pista_com(self, tipo, faixa=1, **kw):
        c = nova(**kw)
        c.obstaculos = [Obstaculo(0, tipo, 60.0, faixa)]
        ir_para_largada(c)
        c.acelerar(True)
        return c

    def rodar_ate_passar(self, c):
        for _ in range(400):
            c.atualizar(0.033)
            if c.jogador.distancia > 70:
                break

    def test_buraco_reduz_velocidade(self):
        c = self.pista_com("buraco")
        antes = None
        while c.jogador.distancia < 55:
            c.atualizar(0.02)
            antes = c.jogador.velocidade
        self.rodar_ate_passar(c)
        self.assertEqual(c.jogador.colisoes, 1)
        self.assertLess(c.jogador.velocidade, antes)

    def test_desviar_conta_desvio(self):
        c = self.pista_com("buraco")
        c.mudar_faixa(1)
        self.rodar_ate_passar(c)
        self.assertEqual(c.jogador.colisoes, 0)
        self.assertEqual(c.jogador.desvios, 1)

    def test_escudo_absorve_obstaculo(self):
        c = self.pista_com("obra", inventario={"escudo": 1})
        self.rodar_ate_passar(c)
        self.assertEqual(c.jogador.colisoes, 0)
        self.assertEqual(c.jogador.escudos, 0)
        self.assertEqual(c.jogador.escudos_usados, 1)

    def test_burocracia_causa_pane(self):
        c = self.pista_com("burocracia")
        while c.jogador.distancia < 61:
            c.atualizar(0.02)
        self.assertGreater(c.jogador.stun_t, 1.0)

    def test_pix_da_credito_na_corrida(self):
        c = self.pista_com("pix")
        self.rodar_ate_passar(c)
        self.assertEqual(c.jogador.creditos_ganhos, 1)
        self.assertEqual(c.jogador.pickups, 1)

    def test_imposto_limitado_ao_saldo(self):
        c = self.pista_com("imposto", creditos_disponiveis=0)
        self.rodar_ate_passar(c)
        self.assertEqual(c.jogador.creditos_perdidos, 0)
        c = self.pista_com("imposto", creditos_disponiveis=4)
        self.rodar_ate_passar(c)
        self.assertEqual(c.jogador.creditos_perdidos, 1)

    def test_turbo_pad_cria_boost(self):
        c = self.pista_com("turbo_pad")
        self.rodar_ate_passar(c)
        self.assertTrue(c.jogador.tem_mod("boost"))

    def test_foro_privilegiado_da_escudo(self):
        c = self.pista_com("escudo_pad")
        self.rodar_ate_passar(c)
        self.assertEqual(c.jogador.escudos, 1)

    def test_rachadinha_cancela_nitro(self):
        c = self.pista_com("rachadinha")
        c.usar_nitro()
        self.assertTrue(c.jogador.tem_mod("nitro"))
        self.rodar_ate_passar(c)
        self.assertFalse(c.jogador.tem_mod("nitro"))

    def test_obstaculo_nao_atinge_duas_vezes(self):
        c = self.pista_com("buraco")
        self.rodar_ate_passar(c)
        self.assertEqual(c.jogador.colisoes, 1)

    def test_todos_os_tipos_tem_mensagens_e_efeito(self):
        for tid, t in eventos.TIPOS.items():
            self.assertTrue(t["mensagens"], tid)
            self.assertTrue(t["efeito"], tid)
            self.assertIn("positivo", t)

    def test_promessa_pode_ser_cumprida_ou_nao(self):
        resultados = set()
        for seed in range(30):
            c = nova(rng=random.Random(seed))
            c.obstaculos = [Obstaculo(0, "promessa", 60.0, 1)]
            ir_para_largada(c)
            c.acelerar(True)
            self.rodar_ate_passar(c)
            resultados.add(c.jogador.tem_mod("boost"))
        self.assertEqual(resultados, {True, False})


class TestEventosAleatorios(unittest.TestCase):
    def test_todos_os_eventos_disparam(self):
        for eid in eventos.EVENTOS_ALEATORIOS:
            c = nova(); ir_para_largada(c)
            c.disparar_evento(eid)
            self.assertTrue(c.mensagens)
            c.atualizar(0.1)

    def test_eventos_acontecem_durante_corrida(self):
        c = nova(); limpar_pista(c); ir_para_largada(c)
        c.acelerar(True)
        for _ in range(900):
            if c.atualizar(0.033):
                break
        self.assertGreaterEqual(len(c.eventos_ocorridos), 1)


class TestChegada(unittest.TestCase):
    def correr_ate_o_fim(self, **kw):
        c = nova(**kw)
        ir_para_largada(c)
        c.acelerar(True)
        for _ in range(3000):
            if c.atualizar(0.033):
                break
        return c

    def test_corrida_termina_com_resultado(self):
        c = self.correr_ate_o_fim()
        self.assertEqual(c.estado, "encerrada")
        r = c.resultado()
        self.assertIn(r.resultado, ("vitoria", "derrota", "empate"))
        self.assertTrue(20 < (r.tempo_jogador or r.tempo_rival) < 60)

    def test_so_ha_dois_competidores(self):
        c = nova()
        self.assertEqual(len(c.veiculos), 2)
        self.assertNotEqual(c.jogador.personagem_id, c.rival.personagem_id)

    def test_rival_e_o_outro_personagem(self):
        self.assertEqual(nova(pid="bolsotron").rival.personagem_id, "luladroid")

    def test_vencedor_e_quem_cruza_primeiro(self):
        c = nova(); limpar_pista(c); ir_para_largada(c)
        c.jogador.distancia = c.comprimento - 1
        c.jogador.velocidade = 50
        c.rival.distancia = c.comprimento - 40
        c.rival.velocidade = 50
        c.acelerar(True)
        c.atualizar(0.05)
        self.assertEqual(c.resultado().resultado, "vitoria")
        self.assertIsNone(c.resultado().tempo_rival)

    def test_derrota_quando_rival_chega_primeiro(self):
        c = nova(); limpar_pista(c); ir_para_largada(c)
        c.rival.distancia = c.comprimento - 1
        c.rival.velocidade = 50
        c.atualizar(0.05)
        self.assertEqual(c.resultado().resultado, "derrota")

    def test_empate_por_fotofinish(self):
        c = nova(); limpar_pista(c); ir_para_largada(c)
        for v in c.veiculos:
            v.distancia = c.comprimento - 0.5
            v.velocidade = 50
            v.acelerando = False
        c.rival.atraso_largada = 99
        c.atualizar(0.05)
        self.assertEqual(c.resultado().resultado, "empate")

    def test_resultado_registra_consumo(self):
        c = nova(inventario={"nitro": 2, "turbo": 1, "escudo": 1}); limpar_pista(c)
        ir_para_largada(c)
        c.usar_nitro(); c.usar_turbo()
        c.atualizar(0.05)
        c.jogador.distancia = c.comprimento + 1
        c.atualizar(0.05)
        r = c.resultado()
        self.assertEqual(r.consumidos["nitro"], 0)   # usou só a carga grátis
        self.assertEqual(r.consumidos["turbo"], 1)

    def test_depois_de_encerrada_nao_muda(self):
        c = self.correr_ate_o_fim()
        d = c.jogador.distancia
        c.atualizar(1.0)
        self.assertEqual(c.jogador.distancia, d)


class TestIA(unittest.TestCase):
    def test_cpu_termina_sozinha(self):
        c = nova(); ir_para_largada(c)
        for _ in range(3000):
            if c.atualizar(0.033):
                break
        self.assertTrue(c.rival.terminou or c.jogador.terminou)
        self.assertGreater(c.rival.distancia, 400)

    def test_cpu_desvia_de_obstaculos(self):
        desvios = colisoes = 0
        for seed in range(20):
            c = nova(rng=random.Random(seed), dificuldade="dificil")
            ir_para_largada(c)
            for _ in range(3000):
                if c.atualizar(0.033):
                    break
            colisoes += c.rival.colisoes
        self.assertLess(colisoes / 20, 12)

    def test_dificuldade_afeta_potencia(self):
        f = nova(dificuldade="facil").rival.potencia
        d = nova(dificuldade="dificil").rival.potencia
        self.assertLess(f, d)


if __name__ == "__main__":
    unittest.main()
