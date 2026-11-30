"""Testes da interface.

Usa o tkinter REAL quando há monitor disponível; caso contrário usa o Tk simulado
(tests/fake_tk.py), que valida opções, métodos e geometria como o Tk de verdade.
"""
import _caminho  # noqa: F401
import random
import sys
import tempfile
import unittest


def _tk_real_funciona():
    try:
        import tkinter as tk
        r = tk.Tk()
        r.destroy()
        return True
    except Exception:
        return False


USANDO_FAKE = not _tk_real_funciona()
if USANDO_FAKE:
    for nome in [n for n in sys.modules if n == "tkinter" or n.startswith("tkinter.")]:
        del sys.modules[nome]
    import fake_tk
    fake_tk.instalar()

import tkinter as tk  # noqa: E402
from tkinter import messagebox  # noqa: E402

from _apoio import FakeBackend  # noqa: E402
from src import pistas  # noqa: E402
from src.audio import Som  # noqa: E402
from src.interface import NAVEGACAO, GameApp  # noqa: E402
from src.persistencia import Repositorio  # noqa: E402


def pump(root, ms=100):
    """Roda os after() pendentes por `ms` milissegundos."""
    if USANDO_FAKE:
        root.rodar(ms)
    else:
        import time
        fim = time.time() + ms / 1000
        while time.time() < fim:
            root.update()
            time.sleep(0.005)


class BaseGUI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        # diálogos de confirmação respondem "sim" sem abrir janela
        self._askyesno = messagebox.askyesno
        messagebox.askyesno = lambda *a, **k: True
        self.root = tk.Tk()
        self.app = GameApp(self.root, Repositorio(self.tmp.name), random.Random(4))
        self.som = FakeBackend()          # nenhum teste toca som de verdade
        self.app.som = Som(backend=self.som)

    def tearDown(self):
        messagebox.askyesno = self._askyesno
        try:
            self.root.destroy()
        except Exception:
            pass
        self.tmp.cleanup()

    def tecla(self, keysym, soltar=True):
        class Ev:
            pass
        ev = Ev()
        ev.keysym = keysym
        self.app._tecla_press(ev)
        if soltar:
            self.app._tecla_release(ev)
            # um toque humano dura mais que a folga anti-auto-repeat (40 ms)
            self.app.teclado.limpar()


class TestNavegacao(BaseGUI):
    def test_todas_as_telas_abrem(self):
        for nome in list(self.app.telas):
            if nome in ("resultado",):
                continue
            self.app.mostrar(nome)
            pump(self.root, 150)
            self.assertEqual(self.app.tela_atual, nome)

    def test_titulo_e_menu(self):
        self.assertIn("CyberRachadinha 2077", self.root.title())
        self.assertEqual(len(NAVEGACAO), 7)

    def test_tela_inexistente(self):
        with self.assertRaises(KeyError):
            self.app.mostrar("nao_existe")


class TestSelecaoComImagens(BaseGUI):
    def test_cartoes_mostram_as_imagens(self):
        self.app.mostrar("personagem")
        pump(self.root, 100)
        t = self.app.telas["personagem"]
        for pid, carta in t.cartas.items():
            self.assertIsNotNone(carta["foto"], pid)
            self.assertGreater(carta["foto"].width(), 100)
            self.assertLessEqual(carta["foto"].width(), 260)

    def test_imagem_e_responsiva(self):
        self.app.mostrar("personagem")
        t = self.app.telas["personagem"]
        t.area_cartas.winfo_height = lambda: 1000
        t.area_cartas.winfo_width = lambda: 1000
        t._redimensionar()
        grande = t.cartas["luladroid"]["foto"].width()
        t.area_cartas.winfo_height = lambda: 400
        t._redimensionar()
        pequena = t.cartas["luladroid"]["foto"].width()
        self.assertGreater(grande, pequena)
        self.assertLessEqual(grande, 260)
        # as duas imagens sempre têm o mesmo tamanho
        self.assertEqual(t.cartas["bolsotron"]["foto"].width(), pequena)

    def test_imagem_certa_para_cada_personagem(self):
        self.app.mostrar("personagem")
        pump(self.root, 100)
        t = self.app.telas["personagem"]
        for pid, carta in t.cartas.items():
            if USANDO_FAKE:
                self.assertIn(pid, carta["foto"].arquivo)


class TestPersonagemEPistas(BaseGUI):
    def test_escolher_personagem_e_rival(self):
        t = self.app.telas["personagem"]
        self.app.mostrar("personagem")
        t._escolher("bolsotron")
        self.assertEqual(self.app.perfil.personagem, "bolsotron")
        self.assertTrue(self.app.repo.arq_perfil.exists())
        self.assertIn("Luladroid", t.var_msg.get())

    def test_salvar_nome(self):
        t = self.app.telas["personagem"]
        self.app.mostrar("personagem")
        t.var_nome.set("  Maria da Silva Sauro de Souza Pereira  ")
        t._salvar_nome()
        self.assertEqual(len(self.app.perfil.nome), 20)

    def test_dificuldade_na_tela_de_pistas(self):
        t = self.app.telas["pistas"]
        self.app.mostrar("pistas")
        t.var_dif.set("Difícil")
        t._mudou_dificuldade()
        self.assertEqual(self.app.config["dificuldade"], "dificil")
        self.assertEqual(self.app.repo.carregar_config()["dificuldade"], "dificil")


class TestCorridaCompleta(BaseGUI):
    def correr(self, segundos_max=120, acelerar=True):
        self.app.iniciar_corrida("sao_paulo")
        self.assertEqual(self.app.tela_atual, "corrida")
        if acelerar:
            self.tecla("space", soltar=False)
        # em tempo simulado: cada pump roda os after() de 30 ms
        t = 0
        while self.app.tela_atual == "corrida" and t < segundos_max * 1000:
            pump(self.root, 100)
            t += 100
        return t

    @unittest.skipUnless(USANDO_FAKE, "usa relógio simulado (rápido); o Tk real roda em tempo real")
    def test_corrida_ate_o_resultado(self):
        """Corrida inteira pelo loop after() da interface, com relógio simulado."""
        import src.tela_corrida as tc

        class Relogio:
            t = 0.0

            def perf_counter(self):
                return self.t
        rel = Relogio()
        original, tc.time = tc.time, rel
        try:
            self.app.iniciar_corrida("sao_paulo")
            self.tecla("space", soltar=False)
            passos = 0
            while self.app.tela_atual == "corrida" and passos < 6000:
                rel.t += 0.033
                self.root.rodar(33)
                passos += 1
        finally:
            tc.time = original
        self.assertEqual(self.app.tela_atual, "resultado")
        self.assertLess(passos, 3000)
        self.assertEqual(self.app.perfil.estatisticas["corridas"], 1)
        self.assertEqual(len(self.app.ranking), 1)
        self.assertTrue(self.app.repo.arq_perfil.exists())
        self.assertTrue(self.app.repo.arq_ranking.exists())
        self.assertTrue(self.app.telas["resultado"].var_corpo.get())

    def test_teclas_da_corrida(self):
        self.app.iniciar_corrida("rio")
        c = self.app.telas["corrida"].corrida
        c.estado = "correndo"
        self.tecla("Left")
        self.assertEqual(c.jogador.faixa_alvo, 0)
        self.tecla("d")
        self.tecla("d")
        self.assertEqual(c.jogador.faixa_alvo, 2)
        self.tecla("n")
        self.assertTrue(c.jogador.tem_mod("nitro"))
        self.tecla("p")
        self.assertTrue(c.pausada)
        self.tecla("Left")          # pausado: não muda de faixa
        self.assertEqual(c.jogador.faixa_alvo, 2)
        self.tecla("Escape")
        self.assertFalse(c.pausada)

    def test_auto_repeat_nao_troca_varias_faixas(self):
        self.app.iniciar_corrida("rio")
        c = self.app.telas["corrida"].corrida
        c.estado = "correndo"
        self.tecla("Right", soltar=False)
        self.tecla("Right", soltar=False)   # repetição do teclado
        self.tecla("Right", soltar=False)
        self.assertEqual(c.jogador.faixa_alvo, 2)
        self.app.teclado.limpar()

    def test_abandonar_nao_altera_perfil(self):
        self.app.iniciar_corrida("rio")
        self.app.telas["corrida"]._abandonar()
        self.assertEqual(self.app.tela_atual, "pistas")
        self.assertEqual(self.app.perfil.estatisticas["corridas"], 0)

    def test_nav_bloqueada_na_corrida(self):
        self.app.iniciar_corrida("rio")
        for b in self.app.botoes_nav.values():
            self.assertEqual(b.cget("state"), "disabled")
        self.app.mostrar("inicio")
        for b in self.app.botoes_nav.values():
            self.assertEqual(b.cget("state"), "normal")


class TestSomDaVitoria(BaseGUI):
    def _correr_ate_o_fim(self):
        import src.tela_corrida as tc

        class Relogio:
            t = 0.0

            def perf_counter(self):
                return self.t
        rel = Relogio()
        original, tc.time = tc.time, rel
        try:
            self.app.iniciar_corrida("sao_paulo")
            self.tecla("space", soltar=False)
            passos = 0
            while self.app.tela_atual == "corrida" and passos < 6000:
                rel.t += 0.033
                self.root.rodar(33)
                passos += 1
        finally:
            tc.time = original
        self.assertEqual(self.app.tela_atual, "resultado")

    @unittest.skipUnless(USANDO_FAKE, "usa relógio simulado")
    def test_toca_o_audio_de_quem_ganhou_a_corrida(self):
        from pathlib import Path
        self._correr_ate_o_fim()
        ultimo = self.app.perfil.historico[-1]["resultado"]
        meu = self.app.perfil.personagem
        esperado = {"vitoria": meu, "derrota": "bolsotron" if meu == "luladroid" else "luladroid"}.get(ultimo)
        if esperado is None:
            self.assertEqual(self.som.tocados, [])
        else:
            self.assertEqual(len(self.som.tocados), 1)
            self.assertEqual(Path(self.som.tocados[0]).name, esperado + ".mp3")

    @unittest.skipUnless(USANDO_FAKE, "usa relógio simulado")
    def test_som_desligado_nao_toca(self):
        self.app.config["som"] = False
        self._correr_ate_o_fim()
        self.assertEqual(self.som.tocados, [])

    def test_ambos_os_personagens_tocam_seu_audio(self):
        from pathlib import Path
        from src import corrida as motor
        for pid in ("luladroid", "bolsotron"):
            self.som.tocados.clear()
            self.app.perfil.personagem = pid
            c = motor.Corrida("rio", pid, rng=random.Random(1))
            while c.estado == "contagem":
                c.atualizar(0.05)
            c.jogador.distancia = c.comprimento + 1
            c.jogador.velocidade = 50
            c.atualizar(0.05)
            self.app.tocar_vitoria(c.resultado())
            self.assertEqual(Path(self.som.tocados[-1]).name, pid + ".mp3")

    def test_nova_corrida_para_o_som(self):
        antes = self.som.paradas
        self.app.iniciar_corrida("rio")
        self.assertGreater(self.som.paradas, antes)

    def test_botao_testar_som_e_opcao_persistem(self):
        self.app.mostrar("config")
        t = self.app.telas["config"]
        t.var_som.set(False)
        t._salvar()
        self.assertFalse(self.app.repo.carregar_config()["som"])
        t._testar_som()
        self.assertEqual(len(self.som.tocados), 1)
        self.assertIn("Tocando", t.var_msg.get())


class TestFinalizacao(BaseGUI):
    def test_finalizar_corrida_registra_tudo(self):
        from src import corrida as motor
        c = motor.Corrida("rio", "luladroid", rng=random.Random(1))
        while c.estado == "contagem":
            c.atualizar(0.05)
        c.jogador.distancia = c.comprimento + 1
        c.jogador.velocidade = 50
        c.atualizar(0.05)
        antes = self.app.perfil.creditos
        info = self.app.finalizar_corrida(c)
        self.assertEqual(info["resultado"].resultado, "vitoria")
        self.assertGreater(self.app.perfil.creditos, antes)
        self.assertEqual(self.app.tela_atual, "resultado")
        self.assertIn("VITÓRIA", self.app.telas["resultado"].var_titulo.get())
        self.assertEqual(self.app.repo.carregar_perfil().estatisticas["vitorias"], 1)
        self.assertEqual(self.app.repo.carregar_ranking()[0]["pista"], "rio")

    def test_derrota_tambem_vai_pro_ranking(self):
        from src import corrida as motor
        c = motor.Corrida("rio", "bolsotron", rng=random.Random(1))
        while c.estado == "contagem":
            c.atualizar(0.05)
        c.rival.distancia = c.comprimento + 1
        c.rival.velocidade = 50
        c.atualizar(0.05)
        info = self.app.finalizar_corrida(c)
        self.assertEqual(info["resultado"].resultado, "derrota")
        self.assertIn("DERROTA", self.app.telas["resultado"].var_titulo.get())
        self.assertEqual(self.app.perfil.estatisticas["derrotas"], 1)


class TestLojaESabatina(BaseGUI):
    def test_comprar_na_loja_pela_interface(self):
        self.app.perfil.creditos = 30
        self.app.mostrar("loja")
        t = self.app.telas["loja"]
        t._comprar_consumivel("nitro")
        t._comprar_melhoria("motor")
        self.assertEqual(self.app.perfil.inventario["nitro"], 1)
        self.assertEqual(self.app.perfil.melhorias["motor"], 1)
        self.assertEqual(self.app.repo.carregar_perfil().melhorias["motor"], 1)
        self.assertIn("CRÉDITOS", self.app.var_creditos.get())

    def test_compra_sem_saldo_mostra_mensagem(self):
        self.app.perfil.creditos = 0
        self.app.mostrar("loja")
        t = self.app.telas["loja"]
        t._comprar_melhoria("pneus")
        self.assertIn("insuficientes", t.var_msg.get())

    def test_sabatina_acerto_da_creditos(self):
        self.app.perfil.creditos = 0
        self.app.mostrar("sabatina")
        t = self.app.telas["sabatina"]
        self.assertIsNotNone(t.apresentacao)
        creditos_q = t.apresentacao.questao["creditos"]
        t._responder(t.apresentacao.correta)
        self.assertEqual(self.app.perfil.creditos, creditos_q)
        self.assertIn("Correto", t.var_feedback.get())
        t._responder(0)    # segunda resposta é ignorada
        self.assertEqual(self.app.perfil.creditos, creditos_q)

    def test_sabatina_erro(self):
        self.app.mostrar("sabatina")
        t = self.app.telas["sabatina"]
        errada = (t.apresentacao.correta + 1) % 4
        t._responder(errada)
        self.assertIn("Errou", t.var_feedback.get())
        self.assertEqual(self.app.perfil.estatisticas["erros"], 1)

    def test_sabatina_filtra_nivel(self):
        self.app.mostrar("sabatina")
        t = self.app.telas["sabatina"]
        t.var_nivel.set("Avançado")
        for _ in range(10):
            t.nova_pergunta()
            self.assertEqual(t.apresentacao.questao["nivel"], "Avançado")


class TestRankingEConfig(BaseGUI):
    def test_ranking_exibe_linhas(self):
        self.app.ranking = [{"nome": "A", "pontos": 900, "pista": "rio", "personagem": "luladroid",
                             "resultado": "vitoria", "tempo": 29.5, "data": "2077-01-01"},
                            {"nome": "B", "pontos": 400, "pista": "sertao", "personagem": "bolsotron",
                             "resultado": "derrota", "tempo": None, "data": "2077-01-02"}]
        self.app.mostrar("ranking")
        t = self.app.telas["ranking"]
        if USANDO_FAKE:
            self.assertEqual(len(t.arvore.linhas), 2)
        t.var_filtro.set(pistas.PISTAS["rio"]["nome"])
        t._preencher()
        if USANDO_FAKE:
            self.assertEqual(len(t.arvore.linhas), 1)

    def test_config_salva(self):
        self.app.mostrar("config")
        t = self.app.telas["config"]
        t.var_dif.set("facil")
        t.var_auto.set(True)
        t._salvar()
        c = self.app.repo.carregar_config()
        self.assertEqual(c["dificuldade"], "facil")
        self.assertTrue(c["aceleracao_automatica"])

    def test_zerar_progresso(self):
        self.app.perfil.creditos = 99
        self.app.salvar()
        self.app.mostrar("config")
        self.app.telas["config"]._zerar_progresso()
        self.assertEqual(self.app.perfil.creditos, 5)
        self.assertTrue(self.app.repo.arq_perfil.with_suffix(".json.bak").exists())


if __name__ == "__main__":
    unittest.main()
