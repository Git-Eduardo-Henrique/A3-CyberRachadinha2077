import _caminho  # noqa: F401
import unittest

from src import personagens


class TestPersonagens(unittest.TestCase):
    def test_somente_dois_personagens(self):
        self.assertEqual(set(personagens.PERSONAGENS), {"luladroid", "bolsotron"})
        self.assertEqual(len(personagens.IDS), 2)

    def test_rival_e_o_outro(self):
        self.assertEqual(personagens.rival_de("luladroid"), "bolsotron")
        self.assertEqual(personagens.rival_de("bolsotron"), "luladroid")
        with self.assertRaises(KeyError):
            personagens.rival_de("outro")

    def test_melhorias_aumentam_desempenho(self):
        base = personagens.atributos_fisicos("luladroid")
        top = personagens.atributos_fisicos("luladroid", {"motor": 3, "pneus": 3, "tanque": 3})
        self.assertGreater(top["accel"], base["accel"])
        self.assertGreater(top["vmax"], base["vmax"])
        self.assertGreater(top["nitro_dur"], base["nitro_dur"])
        self.assertLess(top["penalidade_mult"], base["penalidade_mult"])

    def test_falas_existem(self):
        import random
        rng = random.Random(1)
        for pid in personagens.IDS:
            for tipo in ("largada", "vitoria", "derrota", "batida"):
                self.assertTrue(personagens.fala_aleatoria(pid, tipo, rng))


if __name__ == "__main__":
    unittest.main()
