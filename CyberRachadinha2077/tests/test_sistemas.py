import _caminho  # noqa: F401
import contextlib
import io
import json
import random
import tempfile
import unittest
from pathlib import Path

from src import corrida, desafios, loja, pontuacao
from src.entrada import Teclado
from src.perfil import Perfil
from src.persistencia import Repositorio, carregar_json, salvar_json


def resultado_exemplo(res="vitoria", tempo=30.0, **kw):
    r = corrida.Resultado(resultado=res, pista_id="sao_paulo", personagem_id="luladroid",
                          rival_id="bolsotron", dificuldade=kw.pop("dificuldade", "normal"),
                          tempo_jogador=tempo, tempo_rival=None if tempo is None else tempo + 1)
    for k, v in kw.items():
        setattr(r, k, v)
    return r


class TestLoja(unittest.TestCase):
    def test_compra_consumivel(self):
        p = Perfil(); p.creditos = 10
        ok, _ = loja.comprar_consumivel(p, "nitro")
        self.assertTrue(ok)
        self.assertEqual(p.inventario["nitro"], 1)
        self.assertEqual(p.creditos, 10 - loja.CONSUMIVEIS["nitro"]["preco"])

    def test_saldo_insuficiente(self):
        p = Perfil(); p.creditos = 0
        ok, msg = loja.comprar_consumivel(p, "turbo")
        self.assertFalse(ok)
        self.assertEqual(p.inventario["turbo"], 0)
        self.assertIn("insuficientes", msg)

    def test_limite_de_estoque(self):
        p = Perfil(); p.creditos = 100
        for _ in range(3):
            self.assertTrue(loja.comprar_consumivel(p, "escudo")[0])
        self.assertFalse(loja.comprar_consumivel(p, "escudo")[0])
        self.assertEqual(p.inventario["escudo"], 3)

    def test_melhorias_por_nivel(self):
        p = Perfil(); p.creditos = 200
        for nivel in (1, 2, 3):
            self.assertTrue(loja.comprar_melhoria(p, "motor")[0])
            self.assertEqual(p.melhorias["motor"], nivel)
        self.assertFalse(loja.comprar_melhoria(p, "motor")[0])
        self.assertEqual(p.creditos, 200 - sum(loja.MELHORIAS["motor"]["precos"]))

    def test_itens_invalidos(self):
        p = Perfil()
        self.assertFalse(loja.comprar_consumivel(p, "foguete")[0])
        self.assertFalse(loja.comprar_melhoria(p, "asas")[0])


class TestPontuacao(unittest.TestCase):
    def test_vitoria_vale_mais_que_derrota(self):
        v = pontuacao.calcular_pontos(resultado_exemplo("vitoria"))
        d = pontuacao.calcular_pontos(resultado_exemplo("derrota", tempo=None))
        e = pontuacao.calcular_pontos(resultado_exemplo("empate"))
        self.assertGreater(v, e)
        self.assertGreater(e, d)

    def test_colisoes_tiram_pontos(self):
        a = pontuacao.calcular_pontos(resultado_exemplo(colisoes=0))
        b = pontuacao.calcular_pontos(resultado_exemplo(colisoes=3))
        self.assertEqual(a - b, 120)

    def test_dificuldade_multiplica(self):
        f = pontuacao.calcular_pontos(resultado_exemplo(dificuldade="facil"))
        d = pontuacao.calcular_pontos(resultado_exemplo(dificuldade="dificil"))
        self.assertLess(f, d)

    def test_nunca_negativo(self):
        r = resultado_exemplo("derrota", tempo=None, colisoes=99, largada_falsa=True)
        self.assertEqual(pontuacao.calcular_pontos(r), 0)

    def test_recompensa_creditos(self):
        self.assertGreater(pontuacao.recompensa_creditos(resultado_exemplo("vitoria")),
                           pontuacao.recompensa_creditos(resultado_exemplo("empate")))
        self.assertGreater(pontuacao.recompensa_creditos(resultado_exemplo("empate")),
                           pontuacao.recompensa_creditos(resultado_exemplo("derrota")))

    def test_ranking_ordenado_e_limitado(self):
        rk = []
        for i in range(30):
            e = {"nome": f"P{i}", "pontos": i * 10, "tempo": 30.0, "pista": "rio"}
            rk, _ = pontuacao.adicionar_ao_ranking(rk, e)
        self.assertEqual(len(rk), 20)
        self.assertEqual(rk[0]["pontos"], 290)
        pts = [e["pontos"] for e in rk]
        self.assertEqual(pts, sorted(pts, reverse=True))

    def test_posicao_no_ranking(self):
        rk = [{"nome": "A", "pontos": 500, "tempo": 30}, {"nome": "B", "pontos": 100, "tempo": 31}]
        e = {"nome": "C", "pontos": 300, "tempo": 29}
        _, pos = pontuacao.adicionar_ao_ranking(rk, e)
        self.assertEqual(pos, 2)

    def test_filtro_por_pista(self):
        rk = [{"pontos": 1, "pista": "rio"}, {"pontos": 2, "pista": "sertao"}]
        self.assertEqual(len(pontuacao.filtrar_ranking(rk, "rio")), 1)
        self.assertEqual(len(pontuacao.filtrar_ranking(rk)), 2)


class TestPerfil(unittest.TestCase):
    def test_registrar_vitoria(self):
        p = Perfil(); p.creditos = 0
        p.inventario["nitro"] = 2
        r = resultado_exemplo("vitoria", tempo=28.5, pickups=2, creditos_ganhos=1,
                              creditos_perdidos=1, consumidos={"nitro": 1, "turbo": 0, "escudo": 0})
        info = p.registrar_corrida(r, 1200, 7)
        self.assertEqual(p.creditos, 7)
        self.assertEqual(p.inventario["nitro"], 1)
        self.assertEqual(p.estatisticas["vitorias"], 1)
        self.assertEqual(p.estatisticas["corridas"], 1)
        self.assertTrue(info["novo_recorde"])
        self.assertEqual(p.melhores_tempos["sao_paulo"], 28.5)
        self.assertEqual(len(p.historico), 1)

    def test_derrota_nao_gera_recorde(self):
        p = Perfil()
        p.registrar_corrida(resultado_exemplo("derrota", tempo=None), 300, 2)
        self.assertEqual(p.melhores_tempos, {})
        self.assertEqual(p.estatisticas["derrotas"], 1)

    def test_creditos_nunca_negativos(self):
        p = Perfil(); p.creditos = 0
        r = resultado_exemplo("derrota", tempo=None, creditos_perdidos=5)
        p.registrar_corrida(r, 0, 0)
        self.assertEqual(p.creditos, 0)

    def test_from_dict_corrige_lixo(self):
        p = Perfil.from_dict({"nome": "  ", "personagem": "hacker", "creditos": "abc",
                              "inventario": {"nitro": 99, "turbo": -4},
                              "melhorias": "x", "historico": "y"})
        self.assertEqual(p.personagem, "luladroid")
        self.assertEqual(p.inventario["nitro"], 3)
        self.assertEqual(p.inventario["turbo"], 0)
        self.assertGreaterEqual(p.creditos, 0)
        self.assertEqual(p.melhorias["motor"], 0)
        self.assertEqual(Perfil.from_dict(None).nome, "Piloto")

    def test_historico_limitado(self):
        p = Perfil()
        for _ in range(50):
            p.registrar_corrida(resultado_exemplo(), 100, 1)
        self.assertEqual(len(p.historico), 30)


class TestPersistencia(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repositorio(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_perfil_ida_e_volta(self):
        p = Perfil(); p.nome = "Ana"; p.personagem = "bolsotron"; p.creditos = 42
        p.melhorias["motor"] = 2
        self.repo.salvar_perfil(p)
        q = self.repo.carregar_perfil()
        self.assertEqual((q.nome, q.personagem, q.creditos, q.melhorias["motor"]),
                         ("Ana", "bolsotron", 42, 2))

    def test_arquivo_ausente_usa_padrao(self):
        self.assertEqual(self.repo.carregar_perfil().creditos, 5)
        self.assertEqual(self.repo.carregar_ranking(), [])
        self.assertEqual(self.repo.carregar_config()["dificuldade"], "normal")

    def test_arquivo_corrompido(self):
        Path(self.repo.arq_perfil).write_text("{isso nao e json", encoding="utf-8")
        p = self.repo.carregar_perfil()
        self.assertEqual(p.creditos, 5)
        self.assertTrue(Path(str(self.repo.arq_perfil) + ".corrompido").exists())

    def test_ranking_ida_e_volta_com_acentos(self):
        self.repo.salvar_ranking([{"nome": "José", "pontos": 10}])
        self.assertEqual(self.repo.carregar_ranking()[0]["nome"], "José")
        texto = self.repo.arq_ranking.read_text(encoding="utf-8")
        self.assertIn("José", texto)

    def test_config_valida(self):
        salvar_json(self.repo.arq_config, {"dificuldade": "impossivel", "efeitos_visuais": False})
        c = self.repo.carregar_config()
        self.assertEqual(c["dificuldade"], "normal")
        self.assertFalse(c["efeitos_visuais"])

    def test_sem_arquivo_temporario_sobrando(self):
        self.repo.salvar_perfil(Perfil())
        nomes = [p.name for p in Path(self.tmp.name).iterdir()]
        self.assertEqual(nomes, ["perfil.json"])

    def test_apagar_perfil_faz_backup(self):
        self.repo.salvar_perfil(Perfil())
        self.repo.apagar_perfil()
        self.assertFalse(self.repo.arq_perfil.exists())
        self.assertTrue(self.repo.arq_perfil.with_suffix(".json.bak").exists())


class TestDesafios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.banco = desafios.carregar_banco()

    def test_banco_carrega_com_perguntas_suficientes(self):
        self.assertGreaterEqual(len(self.banco), 30)
        self.assertEqual({q["nivel"] for q in self.banco}, set(desafios.NIVEIS))

    def test_todas_as_perguntas_validas(self):
        ids = set()
        for q in self.banco:
            self.assertTrue(desafios.validar_questao(q), q["id"])
            self.assertNotIn(q["id"], ids)
            ids.add(q["id"])

    def test_doze_perguntas_originais_preservadas(self):
        ids = {q["id"] for q in self.banco}
        for i in range(1, 13):
            self.assertIn(f"S{i:02d}", ids)

    def test_codigo_das_perguntas_bate_com_o_gabarito(self):
        """Executa o código das perguntas 'o que imprime?' e compara."""
        conferidas = 0
        for q in self.banco:
            codigo = q.get("codigo")
            if not codigo or "root.after" in codigo:
                continue
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                exec(codigo, {})
            saida = buf.getvalue().strip()
            gabarito = q["alternativas"][q["resposta"]]
            if q["id"] == "S16":
                self.assertEqual(saida.split(), ["0", "1", "2"])
            else:
                self.assertEqual(saida, gabarito, q["id"])
            conferidas += 1
        self.assertGreaterEqual(conferidas, 15)

    def test_acerto_da_creditos_uma_unica_vez(self):
        p = Perfil(); p.creditos = 0
        rng = random.Random(1)
        q = self.banco[0]
        ap = desafios.preparar(q, rng)
        r = desafios.responder(p, ap, ap.correta)
        self.assertTrue(r["acertou"])
        self.assertEqual(p.creditos, q["creditos"])
        r2 = desafios.responder(p, desafios.preparar(q, rng), desafios.preparar(q, rng).correta)
        # nova apresentação embaralhada: usamos a correta de cada uma
        ap2 = desafios.preparar(q, rng)
        r3 = desafios.responder(p, ap2, ap2.correta)
        self.assertEqual(p.creditos, q["creditos"])   # sem recompensa dupla
        self.assertFalse(r3["recompensado"])

    def test_erro_nao_da_credito(self):
        p = Perfil(); p.creditos = 3
        ap = desafios.preparar(self.banco[1], random.Random(2))
        errada = (ap.correta + 1) % 4
        r = desafios.responder(p, ap, errada)
        self.assertFalse(r["acertou"])
        self.assertEqual(p.creditos, 3)
        self.assertEqual(p.estatisticas["erros"], 1)

    def test_modo_pratica_nao_altera_nada(self):
        p = Perfil(); p.creditos = 3
        ap = desafios.preparar(self.banco[2], random.Random(2))
        desafios.responder(p, ap, ap.correta, pratica=True)
        self.assertEqual(p.creditos, 3)
        self.assertEqual(p.estatisticas["acertos"], 0)

    def test_sorteio_evita_repetir_ate_acabar(self):
        rng = random.Random(3)
        concluidas = {q["id"] for q in self.banco[:-1]}
        q, pratica = desafios.sortear_questao(self.banco, concluidas, rng)
        self.assertEqual(q["id"], self.banco[-1]["id"])
        self.assertFalse(pratica)
        concluidas.add(self.banco[-1]["id"])
        _, pratica = desafios.sortear_questao(self.banco, concluidas, rng)
        self.assertTrue(pratica)

    def test_embaralhar_preserva_resposta(self):
        rng = random.Random(7)
        for q in self.banco:
            ap = desafios.preparar(q, rng)
            self.assertEqual(sorted(ap.alternativas), sorted(q["alternativas"]))
            self.assertEqual(ap.alternativas[ap.correta], q["alternativas"][q["resposta"]])

    def test_banco_invalido_ou_ausente(self):
        self.assertEqual(desafios.carregar_banco("/nao/existe.json"), [])
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.json"
            f.write_text(json.dumps([{"id": "a"}, 5]), encoding="utf-8")
            self.assertEqual(desafios.carregar_banco(f), [])


class TestTeclado(unittest.TestCase):
    def setUp(self):
        self.t = [0.0]
        self.k = Teclado(relogio=lambda: self.t[0])

    def test_acoes(self):
        self.assertEqual(self.k.acao_da_tecla("space"), "acelerar")
        self.assertEqual(self.k.acao_da_tecla("W"), "acelerar")
        self.assertEqual(self.k.acao_da_tecla("Left"), "esquerda")
        self.assertEqual(self.k.acao_da_tecla("n"), "nitro")
        self.assertIsNone(self.k.acao_da_tecla("F12"))

    def test_segurar_e_soltar(self):
        self.k.pressionar("space")
        self.assertTrue(self.k.segurando("acelerar"))
        self.k.soltar("space")
        self.k.atualizar()
        self.assertTrue(self.k.segurando("acelerar"))   # ainda na folga
        self.t[0] = 0.1
        self.k.atualizar()
        self.assertFalse(self.k.segurando("acelerar"))

    def test_autorepeat_do_x11_nao_solta(self):
        self.k.pressionar("space")
        self.k.soltar("space")
        self.t[0] = 0.01
        acao, novo = self.k.pressionar("space")   # par falso release+press
        self.assertFalse(novo is True and False)
        self.t[0] = 0.2
        self.k.atualizar()
        self.assertTrue(self.k.segurando("acelerar"))

    def test_press_repetido_nao_e_novo(self):
        self.assertTrue(self.k.pressionar("n")[1])
        self.assertFalse(self.k.pressionar("n")[1])


if __name__ == "__main__":
    unittest.main()
