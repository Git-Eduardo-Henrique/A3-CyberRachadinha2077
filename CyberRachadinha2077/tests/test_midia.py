import _caminho  # noqa: F401
import struct
import unittest
from pathlib import Path

from _apoio import FakeBackend
from src import audio, configuracoes as cfg, corrida, imagens, personagens


def dimensoes_png(caminho):
    with open(caminho, "rb") as f:
        cab = f.read(24)
    assert cab[:8] == b"\x89PNG\r\n\x1a\n", caminho
    return struct.unpack(">II", cab[16:24])


class TestImagens(unittest.TestCase):
    def test_todas_as_imagens_existem_com_o_tamanho_certo(self):
        for pid in personagens.IDS:
            for lado in imagens.TAMANHOS:
                arq = imagens.caminho(pid, lado)
                self.assertTrue(arq.exists(), arq)
                self.assertEqual(dimensoes_png(arq), (lado, lado))

    def test_escolher_tamanho(self):
        self.assertEqual(imagens.escolher_tamanho(10000), max(imagens.TAMANHOS))
        self.assertEqual(imagens.escolher_tamanho(150), 144)
        self.assertEqual(imagens.escolher_tamanho(144), 144)
        self.assertEqual(imagens.escolher_tamanho(5), min(imagens.TAMANHOS))
        self.assertEqual(imagens.escolher_tamanho(-300), min(imagens.TAMANHOS))

    def test_imagem_nao_ocupa_a_tela_toda(self):
        self.assertLessEqual(max(imagens.TAMANHOS), 260)


class TestResultadoVencedor(unittest.TestCase):
    def res(self, r):
        return corrida.Resultado(resultado=r, pista_id="rio", personagem_id="luladroid",
                                 rival_id="bolsotron", dificuldade="normal")

    def test_vencedor(self):
        self.assertEqual(self.res("vitoria").vencedor(), "luladroid")
        self.assertEqual(self.res("derrota").vencedor(), "bolsotron")
        self.assertIsNone(self.res("empate").vencedor())


class TestAudio(unittest.TestCase):
    def test_arquivos_de_audio_dos_dois_personagens(self):
        for pid in personagens.IDS:
            arq = audio.caminho_audio(pid)
            self.assertEqual(arq.name, f"{pid}.mp3")
            self.assertTrue(arq.exists(), arq)
            self.assertGreater(arq.stat().st_size, 10_000)

    def test_toca_o_audio_de_quem_venceu(self):
        fb = FakeBackend()
        som = Som = audio.Som(backend=fb)
        r = corrida.Resultado(resultado="vitoria", pista_id="rio", personagem_id="bolsotron",
                              rival_id="luladroid", dificuldade="normal")
        self.assertTrue(som.tocar_vitoria(r))
        self.assertEqual(Path(fb.tocados[-1]).name, "bolsotron.mp3")
        # jogador perdeu: quem ganhou foi a CPU (luladroid)
        r.resultado = "derrota"
        self.assertTrue(som.tocar_vitoria(r))
        self.assertEqual(Path(fb.tocados[-1]).name, "luladroid.mp3")
        self.assertEqual(len(fb.tocados), 2)

    def test_empate_nao_toca(self):
        fb = FakeBackend()
        r = corrida.Resultado(resultado="empate", pista_id="rio", personagem_id="bolsotron",
                              rival_id="luladroid", dificuldade="normal")
        self.assertFalse(audio.Som(backend=fb).tocar_vitoria(r))
        self.assertEqual(fb.tocados, [])

    def test_som_desligado(self):
        fb = FakeBackend()
        som = audio.Som(backend=fb, ativo=False)
        self.assertFalse(som.tocar_personagem("luladroid"))
        self.assertEqual(fb.tocados, [])

    def test_personagem_invalido_e_falhas_nao_quebram(self):
        self.assertFalse(audio.Som(backend=FakeBackend()).tocar_personagem("hacker"))
        self.assertFalse(audio.Som(backend=FakeBackend(falhar=True)).tocar_personagem("luladroid"))
        self.assertFalse(audio.Som(backend=None).tocar_personagem("luladroid"))

    def test_parar_chama_o_backend(self):
        fb = FakeBackend()
        som = audio.Som(backend=fb)
        som.parar()
        self.assertEqual(fb.paradas, 1)

    def test_backend_automatico_nunca_levanta_erro(self):
        som = audio.Som()                 # escolhe sozinho (pode ser None)
        self.assertIn(som.disponivel(), (True, False))

    def test_som_e_opcao_de_configuracao(self):
        self.assertTrue(cfg.CONFIG_PADRAO["som"])


if __name__ == "__main__":
    unittest.main()
