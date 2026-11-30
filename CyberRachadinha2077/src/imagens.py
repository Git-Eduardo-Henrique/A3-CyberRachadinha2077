"""Imagens dos personagens (assets/img) em vários tamanhos.

O Tkinter puro não redimensiona PNG com qualidade e não queremos depender do
Pillow. Por isso o projeto traz cada imagem pré-redimensionada (`<id>_<lado>.png`)
e a interface escolhe o MAIOR tamanho que cabe no espaço disponível.
"""
import tkinter as tk

from . import configuracoes as cfg

TAMANHOS = (112, 144, 176, 208, 240)
PASTA = cfg.PASTA_ASSETS / "img"
_cache = {}


def caminho(personagem_id, lado):
    return PASTA / f"{personagem_id}_{lado}.png"


def escolher_tamanho(disponivel):
    """Maior tamanho que cabe em `disponivel` px (no mínimo o menor tamanho)."""
    cabem = [t for t in TAMANHOS if t <= disponivel]
    return max(cabem) if cabem else TAMANHOS[0]


def obter(root, personagem_id, lado):
    """Devolve um tk.PhotoImage (em cache) ou None se o arquivo não puder ser lido."""
    chave = (personagem_id, lado)
    if chave not in _cache:
        try:
            _cache[chave] = tk.PhotoImage(master=root, file=str(caminho(personagem_id, lado)))
        except (tk.TclError, OSError):
            return None
    return _cache[chave]


def limpar_cache():
    _cache.clear()
