"""Som de vitória: toca o MP3 do personagem que venceu a corrida.

Não usa bibliotecas externas (só a biblioteca padrão):
  - Windows: MCI (winmm.dll) via ctypes, que toca MP3 sem travar a janela;
  - macOS:   comando `afplay`;
  - Linux:   o primeiro player encontrado entre ffplay, mpg123, mpv e cvlc.
Se nada disso existir, o jogo continua normalmente, só que em silêncio.
"""
import shutil
import subprocess
import sys

from . import configuracoes as cfg
from . import personagens


def caminho_audio(personagem_id):
    return cfg.PASTA_ASSETS / "audio" / f"{personagem_id}.mp3"


class BackendWindows:
    ALIAS = "cyberrachadinha_som"

    def __init__(self):
        import ctypes
        self._ctypes = ctypes
        self._mci = ctypes.windll.winmm.mciSendStringW

    def _cmd(self, comando):
        buf = self._ctypes.create_unicode_buffer(256)
        return self._mci(comando, buf, 255, 0)

    def tocar(self, arquivo):
        self.parar()
        if self._cmd(f'open "{arquivo}" type mpegvideo alias {self.ALIAS}') != 0:
            return False
        return self._cmd(f"play {self.ALIAS}") == 0

    def parar(self):
        self._cmd(f"stop {self.ALIAS}")
        self._cmd(f"close {self.ALIAS}")


class BackendProcesso:
    """Toca chamando um player externo em segundo plano (macOS/Linux)."""

    def __init__(self, comando_base):
        self.comando_base = list(comando_base)
        self.processo = None

    def tocar(self, arquivo):
        self.parar()
        self.processo = subprocess.Popen(self.comando_base + [str(arquivo)],
                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True

    def parar(self):
        if self.processo is not None and self.processo.poll() is None:
            self.processo.terminate()
        self.processo = None


PLAYERS_LINUX = (
    ("ffplay", ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"]),
    ("mpg123", ["mpg123", "-q"]),
    ("mpv", ["mpv", "--no-video", "--really-quiet"]),
    ("cvlc", ["cvlc", "--play-and-exit", "--quiet"]),
)


def escolher_backend():
    """Cria o melhor backend para o sistema, ou None se não houver como tocar."""
    try:
        if sys.platform.startswith("win"):
            return BackendWindows()
        if sys.platform == "darwin":
            return BackendProcesso(["afplay"]) if shutil.which("afplay") else None
        for exe, comando in PLAYERS_LINUX:
            if shutil.which(exe):
                return BackendProcesso(comando)
    except Exception:
        return None
    return None


class Som:
    """Interface simples usada pelo jogo. `backend` pode ser injetado nos testes."""

    AUTO = object()

    def __init__(self, backend=AUTO, ativo=True):
        self._backend = backend
        self.ativo = ativo

    @property
    def backend(self):
        if self._backend is Som.AUTO:
            self._backend = escolher_backend()
        return self._backend

    def disponivel(self):
        return self.backend is not None

    def tocar_personagem(self, personagem_id):
        """Toca o MP3 do personagem. Devolve True se o som foi iniciado."""
        if not self.ativo or personagem_id not in personagens.PERSONAGENS:
            return False
        arquivo = caminho_audio(personagem_id)
        if not arquivo.exists() or self.backend is None:
            return False
        try:
            return bool(self.backend.tocar(str(arquivo)))
        except Exception:
            return False

    def tocar_vitoria(self, resultado):
        """Toca o áudio de quem VENCEU (jogador ou CPU). Empate não toca nada."""
        vencedor = resultado.vencedor()
        return self.tocar_personagem(vencedor) if vencedor else False

    def parar(self):
        if self._backend not in (None, Som.AUTO):
            try:
                self._backend.parar()
            except Exception:
                pass
