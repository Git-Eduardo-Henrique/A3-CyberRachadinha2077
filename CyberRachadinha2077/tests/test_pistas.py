import _caminho  # noqa: F401
import random
import unittest

from src import eventos, pistas


class TestPistas(unittest.TestCase):
    def test_cinco_pistas_brasileiras(self):
        self.assertEqual(len(pistas.ORDEM), 5)
        for pid in pistas.ORDEM:
            p = pistas.obter(pid)
            self.assertGreater(p["comprimento"], 1000)
            for tipo in p["pesos"]:
                self.assertIn(tipo, eventos.TIPOS, f"{pid}: tipo desconhecido {tipo}")

    def test_obstaculos_ordenados_e_dentro_da_pista(self):
        for pid in pistas.ORDEM:
            obs = pistas.gerar_obstaculos(pid, random.Random(3))
            self.assertGreater(len(obs), 10)
            dist = [o.distancia for o in obs]
            self.assertEqual(dist, sorted(dist))
            self.assertGreater(min(dist), 100)
            self.assertLess(max(dist), pistas.obter(pid)["comprimento"])

    def test_sempre_existe_faixa_livre(self):
        for pid in pistas.ORDEM:
            for seed in range(30):
                obs = pistas.gerar_obstaculos(pid, random.Random(seed))
                for i, o in enumerate(obs):
                    grupo = [x for x in obs if abs(x.distancia - o.distancia) < 8
                             and not eventos.eh_positivo(x.tipo)]
                    self.assertLess(len({x.faixa for x in grupo}), 3)

    def test_mesmo_seed_mesma_pista(self):
        a = pistas.gerar_obstaculos("rio", random.Random(9))
        b = pistas.gerar_obstaculos("rio", random.Random(9))
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
