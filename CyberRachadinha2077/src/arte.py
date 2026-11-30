"""Desenhos vetoriais do jogo (tudo feito com Canvas, sem imagens externas).

Cada função recebe o canvas e coordenadas em pixels. Os desenhos não conhecem a
física: quem decide posição e escala é a interface (ver cena.py).
"""
import math
import random

from . import eventos, personagens
from .tema import COR, misturar

FAMILIA = "Helvetica"
FAMILIA_MONO = "Courier"


def configurar(fontes):
    """Recebe as fontes escolhidas pelo tema (família de texto e mono)."""
    global FAMILIA, FAMILIA_MONO
    FAMILIA = fontes["negrito"][0]
    FAMILIA_MONO = fontes["mono"][0]


def _fonte(tamanho, mono=False):
    return (FAMILIA_MONO if mono else FAMILIA, max(6, int(tamanho)), "bold")


# ---------------------------------------------------------------- primitivas
def estrela(c, cx, cy, r, fill, outline=""):
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts += [cx + rr * math.cos(ang), cy + rr * math.sin(ang)]
    c.create_polygon(*pts, fill=fill, outline=outline)


def caixa_arredondada(c, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    c.create_polygon(*pts, smooth=True, **kw)


def faixa_perspectiva(c, x1a, x2a, ya, x1b, x2b, yb, fill):
    """Quadrilátero (trapézio) entre duas linhas horizontais."""
    c.create_polygon(x1a, ya, x2a, ya, x2b, yb, x1b, yb, fill=fill, outline="")


# ------------------------------------------------------------- personagens
def cabeca(c, cx, cy, s, pid):
    """Cabeça do robô centrada em (cx, cy). `s` = escala (1.0 ~ 80 px de altura)."""
    p = personagens.obter(pid)
    cor, cor2, neon = p["cor"], p["cor2"], p["neon"]
    cromo = "#C9D3EA"
    sombra = "#7C8AB0"
    # antena
    c.create_line(cx, cy - 36 * s, cx, cy - 50 * s, fill=sombra, width=max(1, 2 * s))
    c.create_oval(cx - 5 * s, cy - 58 * s, cx + 5 * s, cy - 48 * s, fill=cor2, outline="")
    # orelhas
    c.create_rectangle(cx - 42 * s, cy - 10 * s, cx - 33 * s, cy + 12 * s, fill=cor, outline="")
    c.create_rectangle(cx + 33 * s, cy - 10 * s, cx + 42 * s, cy + 12 * s, fill=cor, outline="")
    if pid == personagens.LULADROID:
        # barba de fibra óptica (atrás do rosto, embaixo)
        c.create_polygon(cx - 32 * s, cy + 8 * s, cx + 32 * s, cy + 8 * s, cx + 26 * s, cy + 34 * s,
                         cx + 12 * s, cy + 46 * s, cx, cy + 40 * s, cx - 12 * s, cy + 46 * s,
                         cx - 26 * s, cy + 34 * s, fill="#F4F7FF", outline="")
        for k in (-18, -6, 6, 18):
            c.create_line(cx + k * s, cy + 18 * s, cx + k * 1.2 * s, cy + 38 * s,
                          fill="#B7C4E8", width=max(1, s))
    caixa_arredondada(c, cx - 34 * s, cy - 38 * s, cx + 34 * s, cy + 24 * s, 10 * s,
                      fill=cromo, outline=sombra, width=max(1, 2 * s))
    if pid == personagens.BOLSOTRON:
        # capacete verde com faixa amarela e manchas de camuflagem
        c.create_polygon(cx - 36 * s, cy - 14 * s, cx - 34 * s, cy - 34 * s, cx - 20 * s, cy - 44 * s,
                         cx + 20 * s, cy - 44 * s, cx + 34 * s, cy - 34 * s, cx + 36 * s, cy - 14 * s,
                         cx + 26 * s, cy - 20 * s, cx - 26 * s, cy - 20 * s, fill=cor, outline="")
        c.create_rectangle(cx - 30 * s, cy - 27 * s, cx + 30 * s, cy - 22 * s, fill=cor2, outline="")
        for dx, dy, rr in ((-18, -36, 5), (6, -38, 6), (22, -30, 4)):
            c.create_oval(cx + (dx - rr) * s, cy + (dy - rr * 0.6) * s,
                          cx + (dx + rr) * s, cy + (dy + rr * 0.6) * s, fill="#0F5A2A", outline="")
        if s > 0.55:
            c.create_line(cx + 34 * s, cy + 6 * s, cx + 44 * s, cy + 14 * s, cx + 20 * s, cy + 18 * s,
                          fill="#222B45", width=max(1, 2 * s))   # microfone
            c.create_oval(cx + 16 * s, cy + 15 * s, cx + 24 * s, cy + 23 * s, fill="#222B45", outline="")
    else:
        # testa com estrela
        if s > 0.45:
            estrela(c, cx, cy - 26 * s, 9 * s, cor2, outline=cor)
    # visor
    c.create_rectangle(cx - 27 * s, cy - 14 * s, cx + 27 * s, cy + 5 * s, fill="#10163A", outline=neon,
                       width=max(1, 2 * s))
    c.create_oval(cx - 19 * s, cy - 10 * s, cx - 8 * s, cy + 1 * s, fill=COR["ciano"], outline="")
    c.create_oval(cx + 8 * s, cy - 10 * s, cx + 19 * s, cy + 1 * s, fill=COR["ciano"], outline="")
    # boca
    if pid == personagens.LULADROID:
        c.create_line(cx - 11 * s, cy + 14 * s, cx - 3 * s, cy + 18 * s, cx + 11 * s, cy + 13 * s,
                      fill="#10163A", width=max(1, 2 * s), smooth=True)
    else:
        c.create_line(cx - 10 * s, cy + 15 * s, cx + 10 * s, cy + 15 * s, fill="#10163A",
                      width=max(1, 2 * s))


def retrato(c, cx, cy, tam, pid):
    """Retrato do personagem para as telas de seleção (halo + cabeça)."""
    p = personagens.obter(pid)
    r = tam * 0.55
    c.create_oval(cx - r, cy - r, cx + r, cy + r, fill=misturar(COR["painel"], p["cor"], 0.25),
                  outline=p["neon"], width=3)
    c.create_oval(cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86, fill="",
                  outline=misturar(p["neon"], COR["painel"], 0.5), width=1)
    cabeca(c, cx, cy + tam * 0.04, tam / 85.0, pid)


def kart_traseiro(c, x, y, esc, pid, escudo=False, chama=False, deriva=False, piscar=False):
    """Kart visto por trás. (x, y) = centro da base no chão; esc 1.0 ~ 100 px de largura."""
    p = personagens.obter(pid)
    cor, cor2, neon = p["cor"], p["cor2"], p["neon"]
    s = esc
    c.create_oval(x - 52 * s, y - 6 * s, x + 52 * s, y + 8 * s, fill="#05060F", outline="")
    # pneus
    for lado in (-1, 1):
        x0 = x + lado * 40 * s
        c.create_rectangle(x0 - 10 * s, y - 34 * s, x0 + 10 * s, y + 1 * s, fill="#0B0D1C",
                           outline="#3A4468", width=max(1, s))
    # aerofólio
    c.create_rectangle(x - 46 * s, y - 56 * s, x + 46 * s, y - 48 * s, fill="#141A38",
                       outline=neon, width=max(1, s))
    c.create_rectangle(x - 46 * s, y - 56 * s, x - 36 * s, y - 38 * s, fill=cor, outline="")
    c.create_rectangle(x + 36 * s, y - 56 * s, x + 46 * s, y - 38 * s, fill=cor, outline="")
    # carroceria
    caixa_arredondada(c, x - 38 * s, y - 40 * s, x + 38 * s, y - 6 * s, 8 * s, fill=cor,
                      outline=misturar(cor, "#FFFFFF", 0.4), width=max(1, s))
    c.create_rectangle(x - 38 * s, y - 28 * s, x + 38 * s, y - 22 * s, fill=cor2, outline="")
    # lanternas e escapamentos
    for lado in (-1, 1):
        c.create_rectangle(x + lado * 26 * s - 6 * s, y - 38 * s, x + lado * 26 * s + 6 * s, y - 32 * s,
                           fill="#FF2B2B", outline="")
        c.create_oval(x + lado * 18 * s - 6 * s, y - 14 * s, x + lado * 18 * s + 6 * s, y - 4 * s,
                      fill="#1A1F3A", outline="#7C8AB0")
    if chama:
        for lado in (-1, 1):
            x0 = x + lado * 18 * s
            c.create_polygon(x0 - 7 * s, y - 6 * s, x0 + 7 * s, y - 6 * s, x0, y + 34 * s,
                             fill=COR["ciano"], outline="")
            c.create_polygon(x0 - 3 * s, y - 6 * s, x0 + 3 * s, y - 6 * s, x0, y + 18 * s,
                             fill="#FFFFFF", outline="")
    # piloto
    cabeca(c, x, y - 76 * s, 0.62 * s, pid)
    if escudo:
        c.create_oval(x - 62 * s, y - 118 * s, x + 62 * s, y + 10 * s, fill="",
                      outline=COR["ciano"], width=max(2, 3 * s))
    if deriva:
        c.create_line(x - 60 * s, y + 4 * s, x - 90 * s, y + 10 * s, fill="#FFFFFF", width=2)
        c.create_line(x + 60 * s, y + 4 * s, x + 90 * s, y + 10 * s, fill="#FFFFFF", width=2)
    if piscar:
        c.create_rectangle(x - 50 * s, y - 120 * s, x + 50 * s, y + 8 * s, fill="", outline="#FFFFFF",
                           width=2)


def kart_lateral(c, x, y, esc, pid, chama=False):
    """Kart de lado, andando para a direita. (x, y) = centro da base no chão."""
    p = personagens.obter(pid)
    cor, cor2, neon = p["cor"], p["cor2"], p["neon"]
    s = esc
    c.create_oval(x - 70 * s, y - 4 * s, x + 70 * s, y + 8 * s, fill="#05060F", outline="")
    if chama:
        c.create_polygon(x - 66 * s, y - 24 * s, x - 66 * s, y - 14 * s, x - 112 * s, y - 19 * s,
                         fill=COR["ciano"], outline="")
    c.create_polygon(x - 68 * s, y - 14 * s, x - 62 * s, y - 34 * s, x - 20 * s, y - 36 * s,
                     x + 20 * s, y - 30 * s, x + 66 * s, y - 24 * s, x + 70 * s, y - 14 * s,
                     fill=cor, outline=misturar(cor, "#FFFFFF", 0.45), width=max(1, s))
    c.create_rectangle(x - 64 * s, y - 24 * s, x + 66 * s, y - 20 * s, fill=cor2, outline="")
    c.create_rectangle(x - 76 * s, y - 52 * s, x - 56 * s, y - 46 * s, fill="#141A38", outline=neon)
    c.create_rectangle(x - 70 * s, y - 50 * s, x - 66 * s, y - 32 * s, fill="#141A38", outline="")
    cabeca(c, x - 4 * s, y - 62 * s, 0.55 * s, pid)
    for rx in (-40, 40):
        c.create_oval(x + (rx - 17) * s, y - 20 * s, x + (rx + 17) * s, y + 14 * s, fill="#0B0D1C",
                      outline="#3A4468", width=max(1, s))
        c.create_oval(x + (rx - 7) * s, y - 10 * s, x + (rx + 7) * s, y + 4 * s, fill=cor2, outline="")


# ----------------------------------------------------------------- obstáculos
def obstaculo(c, tipo_id, x, y, esc, rotulo=True):
    """Desenha um obstáculo/item com a base em (x, y). esc 1.0 ~ 80 px."""
    t = eventos.TIPOS[tipo_id]
    s = esc
    forma = t["forma"]
    cor = t["cor"]
    topo = 40  # altura aproximada para posicionar o rótulo
    if forma == "buraco":
        c.create_oval(x - 40 * s, y - 14 * s, x + 40 * s, y + 8 * s, fill="#3A3F5C", outline="")
        c.create_oval(x - 34 * s, y - 11 * s, x + 34 * s, y + 5 * s, fill="#05060F", outline="")
        c.create_line(x - 36 * s, y - 2 * s, x - 52 * s, y - 8 * s, fill="#3A3F5C", width=max(1, 2 * s))
        c.create_line(x + 34 * s, y - 2 * s, x + 50 * s, y + 5 * s, fill="#3A3F5C", width=max(1, 2 * s))
        topo = 18
    elif forma == "oleo":
        c.create_oval(x - 42 * s, y - 14 * s, x + 42 * s, y + 8 * s, fill="#1B0F3A", outline="")
        c.create_oval(x - 28 * s, y - 10 * s, x + 6 * s, y + 2 * s, fill="#4A2C9A", outline="")
        c.create_line(x - 20 * s, y - 4 * s, x + 10 * s, y - 7 * s, fill=COR["magenta"], width=max(1, 2 * s))
        c.create_line(x - 4 * s, y + 0, x + 26 * s, y - 3 * s, fill=COR["ciano"], width=max(1, 2 * s))
        topo = 18
    elif forma == "obra":
        c.create_rectangle(x - 36 * s, y - 40 * s, x + 36 * s, y - 14 * s, fill="#FFFFFF", outline="#222")
        for k in range(-3, 3):
            c.create_polygon(x + k * 12 * s, y - 40 * s, x + k * 12 * s + 8 * s, y - 40 * s,
                             x + k * 12 * s + 2 * s, y - 14 * s, x + k * 12 * s - 6 * s, y - 14 * s,
                             fill=cor, outline="")
        c.create_rectangle(x - 30 * s, y - 14 * s, x - 24 * s, y, fill="#444A66", outline="")
        c.create_rectangle(x + 24 * s, y - 14 * s, x + 30 * s, y, fill="#444A66", outline="")
        c.create_oval(x - 6 * s, y - 52 * s, x + 6 * s, y - 40 * s, fill="#FFE600", outline="")
        if s > 0.4:
            c.create_text(x, y - 27 * s, text="2093", fill="#111", font=_fonte(10 * s, True))
        topo = 54
    elif forma == "burocracia":
        c.create_rectangle(x - 34 * s, y - 24 * s, x + 34 * s, y, fill="#5B6485", outline="#9AA4B8")
        c.create_rectangle(x - 26 * s, y - 52 * s, x + 26 * s, y - 28 * s, fill="#10163A", outline=COR["ciano"])
        if s > 0.4:
            c.create_text(x, y - 40 * s, text="SENHA 9999", fill=COR["verde"], font=_fonte(7.5 * s, True))
        c.create_rectangle(x - 10 * s, y - 20 * s, x + 10 * s, y - 14 * s, fill="#D9DEEF", outline="")
        topo = 56
    elif forma == "imposto":
        for lado in (-1, 1):
            c.create_rectangle(x + lado * 36 * s - 4 * s, y - 50 * s, x + lado * 36 * s + 4 * s, y,
                               fill="#444A66", outline="")
        c.create_rectangle(x - 36 * s, y - 50 * s, x + 36 * s, y - 34 * s, fill=cor, outline="#222")
        for k in range(-3, 3):
            c.create_rectangle(x + k * 12 * s, y - 50 * s, x + k * 12 * s + 6 * s, y - 34 * s,
                               fill="#222", outline="")
        c.create_oval(x - 14 * s, y - 28 * s, x + 14 * s, y - 4 * s, fill="#FFD400", outline="#B38F00")
        if s > 0.4:
            c.create_text(x, y - 16 * s, text="%", fill="#7A5A00", font=_fonte(14 * s, True))
        topo = 56
    elif forma == "cpi":
        c.create_polygon(x - 4 * s, y - 62 * s, x + 4 * s, y - 62 * s, x + 40 * s, y, x - 40 * s, y,
                         fill=misturar(COR["fundo"], cor, 0.32), outline="")
        c.create_rectangle(x - 22 * s, y - 34 * s, x + 22 * s, y, fill="#1A2350", outline=cor)
        c.create_oval(x - 8 * s, y - 56 * s, x + 8 * s, y - 40 * s, fill="#FFFFFF", outline=cor)
        if s > 0.4:
            c.create_text(x, y - 17 * s, text="CPI", fill=cor, font=_fonte(11 * s, True))
        topo = 66
    elif forma == "rachadinha":
        c.create_rectangle(x - 22 * s, y - 44 * s, x + 22 * s, y, fill="#4A1F7A", outline=cor, width=max(1, s))
        c.create_rectangle(x - 22 * s, y - 30 * s, x + 22 * s, y - 24 * s, fill=cor, outline="")
        if s > 0.4:
            c.create_text(x, y - 38 * s, text="÷2", fill="#FFFFFF", font=_fonte(10 * s, True))
        for dx, dy in ((26, -22), (34, -10), (28, 2)):
            c.create_oval(x + (dx - 5) * s, y + (dy - 5) * s, x + (dx + 5) * s, y + (dy + 5) * s,
                          fill="#FFD400", outline="#B38F00")
        topo = 48
    elif forma == "transito":
        for dx, cc in ((-22, "#FF4D4D"), (20, "#4D8BFF")):
            c.create_rectangle(x + dx * s - 17 * s, y - 28 * s, x + dx * s + 17 * s, y - 4 * s, fill=cc, outline="")
            c.create_rectangle(x + dx * s - 12 * s, y - 40 * s, x + dx * s + 12 * s, y - 28 * s, fill="#222B45", outline="")
            c.create_rectangle(x + dx * s - 14 * s, y - 14 * s, x + dx * s - 6 * s, y - 8 * s, fill="#FFE600", outline="")
            c.create_rectangle(x + dx * s + 6 * s, y - 14 * s, x + dx * s + 14 * s, y - 8 * s, fill="#FFE600", outline="")
        topo = 44
    elif forma == "mare":
        c.create_polygon(x - 44 * s, y, x - 36 * s, y - 24 * s, x - 18 * s, y - 40 * s, x + 4 * s, y - 26 * s,
                         x + 22 * s, y - 38 * s, x + 44 * s, y, fill=cor, outline="", smooth=True)
        c.create_line(x - 30 * s, y - 28 * s, x - 14 * s, y - 38 * s, x + 4 * s, y - 28 * s,
                      fill="#FFFFFF", width=max(1, 3 * s), smooth=True)
        topo = 44
    elif forma == "tora":
        c.create_rectangle(x - 42 * s, y - 24 * s, x + 42 * s, y, fill=cor, outline="#4B2E12")
        c.create_oval(x - 50 * s, y - 24 * s, x - 34 * s, y, fill="#C98B4B", outline="#4B2E12")
        c.create_oval(x + 34 * s, y - 24 * s, x + 50 * s, y, fill="#C98B4B", outline="#4B2E12")
        c.create_line(x - 28 * s, y - 16 * s, x + 24 * s, y - 16 * s, fill="#4B2E12", width=max(1, s))
        topo = 28
    elif forma == "cacto":
        c.create_rectangle(x - 9 * s, y - 56 * s, x + 9 * s, y, fill=cor, outline="#15663A")
        c.create_rectangle(x - 28 * s, y - 38 * s, x - 9 * s, y - 30 * s, fill=cor, outline="#15663A")
        c.create_rectangle(x - 28 * s, y - 52 * s, x - 20 * s, y - 38 * s, fill=cor, outline="#15663A")
        c.create_rectangle(x + 9 * s, y - 30 * s, x + 28 * s, y - 22 * s, fill=cor, outline="#15663A")
        c.create_rectangle(x + 20 * s, y - 46 * s, x + 28 * s, y - 30 * s, fill=cor, outline="#15663A")
        topo = 58
    # ------------------------------------------------------------- itens bons
    elif forma == "pix":
        c.create_polygon(x, y - 54 * s, x + 26 * s, y - 28 * s, x, y - 2 * s, x - 26 * s, y - 28 * s,
                         fill=cor, outline="#FFFFFF", width=max(1, s))
        if s > 0.4:
            c.create_text(x, y - 28 * s, text="PIX", fill="#05231C", font=_fonte(10 * s, True))
        topo = 58
    elif forma == "promessa":
        c.create_rectangle(x - 22 * s, y - 46 * s, x + 22 * s, y - 4 * s, fill=cor, outline="#FFFFFF", width=max(1, s))
        c.create_rectangle(x - 22 * s, y - 28 * s, x + 22 * s, y - 22 * s, fill="#E5192E", outline="")
        c.create_rectangle(x - 3 * s, y - 46 * s, x + 3 * s, y - 4 * s, fill="#E5192E", outline="")
        if s > 0.4:
            c.create_text(x, y - 36 * s, text="?", fill="#222", font=_fonte(11 * s, True))
        topo = 52
    elif forma in ("turbo", "superturbo"):
        n = 3 if forma == "turbo" else 4
        larg = 40 if forma == "turbo" else 52
        for k in range(n):
            yy = y - 4 * s - k * 12 * s
            c.create_polygon(x - larg * s, yy, x, yy - 12 * s, x + larg * s, yy, x + larg * s, yy + 6 * s,
                             x, yy - 6 * s, x - larg * s, yy + 6 * s, fill=cor, outline="")
        topo = 12 * n + 10
    elif forma == "escudo":
        c.create_polygon(x - 24 * s, y - 50 * s, x + 24 * s, y - 50 * s, x + 24 * s, y - 24 * s,
                         x, y - 2 * s, x - 24 * s, y - 24 * s, fill=cor, outline="#FFFFFF", width=max(1, s))
        estrela(c, x, y - 30 * s, 9 * s, "#FFFFFF")
        topo = 56
    elif forma == "nitro":
        c.create_rectangle(x - 14 * s, y - 50 * s, x + 14 * s, y - 2 * s, fill=cor, outline="#FFFFFF", width=max(1, s))
        c.create_rectangle(x - 7 * s, y - 56 * s, x + 7 * s, y - 50 * s, fill="#FFFFFF", outline="")
        if s > 0.4:
            c.create_text(x, y - 26 * s, text="N", fill="#032A30", font=_fonte(14 * s, True))
        topo = 62
    if rotulo and s > 0.45:
        c.create_text(x, y - (topo + 8) * s, text=t["rotulo"], fill=cor, font=_fonte(8 * s + 2, True))


# ------------------------------------------------------------------ cenários
_CACHE = {}


def _dados_cenario(cenario):
    """Gera (uma vez) posições fixas do horizonte de cada cenário."""
    if cenario in _CACHE:
        return _CACHE[cenario]
    rng = random.Random(sum(ord(ch) for ch in cenario) * 97)
    itens, x = [], 0
    while x < 1800:
        larg = rng.randint(34, 80)
        itens.append({"x": x, "w": larg, "h": rng.randint(30, 120), "n": rng.random()})
        x += larg + rng.randint(0, 14)
    _CACHE[cenario] = itens
    return itens


PERIODO_HORIZONTE = 1800


def ceu(c, w, hor, paleta, passos=10):
    for i in range(passos):
        cor = misturar(paleta["ceu_topo"], paleta["ceu_base"], i / (passos - 1))
        c.create_rectangle(0, hor * i / passos, w, hor * (i + 1) / passos + 1, fill=cor, outline="")


def horizonte(c, w, hor, pista, deslocamento=0.0, t=0.0):
    """Céu + silhueta do lugar (parallax). `hor` = y do horizonte."""
    pal = pista["paleta"]
    cen = pista["cenario"]
    ceu(c, w, hor, pal)
    itens = _dados_cenario(cen)
    off = deslocamento % PERIODO_HORIZONTE

    def px(x):
        return (x - off) % PERIODO_HORIZONTE - 60

    if cen == "sao_paulo":
        c.create_oval(w * 0.74, hor * 0.18, w * 0.74 + 54, hor * 0.18 + 54, fill="#FFB3F0", outline="")
        for it in itens:
            x = px(it["x"])
            if -90 < x < w + 90:
                h = it["h"] * hor / 180
                c.create_rectangle(x, hor - h, x + it["w"], hor, fill="#120A2E", outline=pal["destaque"])
                for k in range(int(h // 14)):
                    if (k + it["w"]) % 3:
                        c.create_rectangle(x + 6, hor - h + 6 + k * 14, x + 12, hor - h + 11 + k * 14,
                                           fill=pal["neon2"], outline="")
        x = px(900)   # vão livre vermelho (alusão ao MASP)
        if -200 < x < w + 100:
            c.create_rectangle(x, hor - 70, x + 190, hor - 52, fill="#D1202F", outline="")
            c.create_rectangle(x + 14, hor - 52, x + 22, hor, fill="#D1202F", outline="")
            c.create_rectangle(x + 168, hor - 52, x + 176, hor, fill="#D1202F", outline="")
    elif cen == "brasilia":
        c.create_oval(w * 0.15, hor * 0.5, w * 0.15 + 90, hor * 0.5 + 90, fill="#FFC27A", outline="")
        for it in itens:
            x = px(it["x"])
            if -90 < x < w + 90 and it["n"] > 0.35:
                c.create_rectangle(x, hor - 16 - it["h"] * 0.1, x + it["w"], hor, fill="#0C2236", outline="")
        x = px(700)   # Congresso: duas torres, cúpula e tigela
        if -300 < x < w + 100:
            base = hor
            c.create_rectangle(x - 20, base - 20, x + 220, base, fill="#12324E", outline=pal["borda"])
            c.create_rectangle(x + 84, base - 90, x + 98, base - 20, fill="#1B4A70", outline=pal["borda"])
            c.create_rectangle(x + 108, base - 90, x + 122, base - 20, fill="#1B4A70", outline=pal["borda"])
            c.create_oval(x + 10, base - 38, x + 70, base - 2, fill="#1B4A70", outline=pal["borda"])
            c.create_polygon(x + 140, base - 38, x + 210, base - 38, x + 190, base - 6, x + 160, base - 6,
                             fill="#1B4A70", outline=pal["borda"])
    elif cen == "rio":
        c.create_oval(w * 0.58, hor * 0.42, w * 0.58 + 120, hor * 0.42 + 120, fill="#FFD36B", outline="")
        c.create_rectangle(0, hor - 12, w, hor, fill="#0F3A7A", outline="")
        for it in itens:
            x = px(it["x"] * 1.4)
            if -160 < x < w + 160 and it["n"] > 0.5:
                c.create_polygon(x, hor - 12, x + 60, hor - 12 - it["h"] * 0.9, x + 130, hor - 12,
                                 fill="#150B33", outline="")
        x = px(1000)  # Cristo com LED
        if -80 < x < w + 80:
            c.create_polygon(x - 90, hor - 12, x - 20, hor - 74, x + 20, hor - 74, x + 90, hor - 12,
                             fill="#150B33", outline="")
            c.create_rectangle(x - 3, hor - 118, x + 3, hor - 74, fill="#FFFFFF", outline="")
            c.create_rectangle(x - 26, hor - 110, x + 26, hor - 104, fill="#FFFFFF", outline="")
            c.create_oval(x - 6, hor - 126, x + 6, hor - 114, fill="#FFFFFF", outline="")
    elif cen == "amazonia":
        c.create_oval(w * 0.7, hor * 0.15, w * 0.7 + 70, hor * 0.15 + 70, fill="#D5FFE9", outline="")
        for it in itens:
            x = px(it["x"])
            if -90 < x < w + 90:
                h = it["h"] * hor / 200 + 20
                c.create_rectangle(x + it["w"] / 2 - 4, hor - h, x + it["w"] / 2 + 4, hor, fill="#06281B", outline="")
                cor = "#0B5A3A" if it["n"] > 0.5 else "#0E7A4C"
                c.create_oval(x - 6, hor - h - 24, x + it["w"] + 6, hor - h + 22, fill=cor, outline=pal["borda"])
                if it["n"] > 0.8:
                    c.create_oval(x + 10, hor - h - 8, x + 18, hor - h, fill=pal["destaque"], outline="")
    elif cen == "sertao":
        c.create_oval(w * 0.28, hor * 0.2, w * 0.28 + 150, hor * 0.2 + 150, fill="#FFE08A", outline="")
        c.create_polygon(0, hor, 0, hor - 24, w * 0.3, hor - 10, w * 0.6, hor - 30, w, hor - 12, w, hor,
                         fill="#5A1E52", outline="")
        for it in itens:
            x = px(it["x"] * 1.3)
            if it["n"] > 0.72 and -80 < x < w + 80:   # torre eólica
                c.create_line(x, hor, x, hor - 80, fill="#F2E7FF", width=3)
                ang = t * 1.2 + it["x"]
                for k in range(3):
                    a = ang + k * 2.094
                    c.create_line(x, hor - 80, x + 34 * math.cos(a), hor - 80 + 34 * math.sin(a),
                                  fill="#F2E7FF", width=2)
            elif it["n"] < 0.3 and -80 < x < w + 80:   # cacto no horizonte
                c.create_rectangle(x, hor - 26, x + 6, hor, fill="#1F7A44", outline="")
                c.create_rectangle(x - 8, hor - 18, x, hor - 13, fill="#1F7A44", outline="")


def beira(c, cenario, x, y, esc, lado, i, pal):
    """Elemento ao lado da pista (base em x, y). lado = -1 esquerda, +1 direita."""
    s = esc
    if s < 0.05:
        return
    if cenario == "sao_paulo":
        h = (90 + (i * 37) % 70) * s
        c.create_rectangle(x - 22 * s, y - h, x + 22 * s, y, fill="#150C36", outline=pal["destaque"])
        for k in range(int(h / (14 * s)) if s > 0.15 else 0):
            c.create_rectangle(x - 14 * s, y - h + (6 + k * 14) * s, x + 14 * s, y - h + (10 + k * 14) * s,
                               fill=pal["neon2"] if (i + k) % 2 else pal["destaque"], outline="")
    elif cenario == "brasilia":
        c.create_rectangle(x - 34 * s, y - 34 * s, x + 34 * s, y, fill="#E8EEF8", outline=pal["borda"])
        c.create_rectangle(x - 30 * s, y - 24 * s, x + 30 * s, y - 20 * s, fill="#1B4A70", outline="")
        c.create_line(x + lado * 44 * s, y, x + lado * 44 * s, y - 56 * s, fill="#9AA4B8", width=max(1, 2 * s))
        c.create_oval(x + lado * 44 * s - 5 * s, y - 62 * s, x + lado * 44 * s + 5 * s, y - 54 * s,
                      fill=pal["destaque"], outline="")
    elif cenario == "rio":
        c.create_line(x, y, x + lado * 4 * s, y - 70 * s, fill="#6B3F1D", width=max(1, 5 * s))
        for k in range(5):
            a = -math.pi / 2 + (k - 2) * 0.55
            c.create_line(x + lado * 4 * s, y - 70 * s, x + lado * 4 * s + 36 * s * math.cos(a),
                          y - 70 * s + 30 * s * math.sin(a) + 14 * s, fill="#2EE59D", width=max(1, 3 * s))
    elif cenario == "amazonia":
        h = (70 + (i * 29) % 50) * s
        c.create_rectangle(x - 5 * s, y - h, x + 5 * s, y, fill="#06281B", outline="")
        c.create_oval(x - 30 * s, y - h - 26 * s, x + 30 * s, y - h + 22 * s,
                      fill="#0B6A44" if i % 2 else "#0E8A58", outline=pal["borda"])
        if i % 3 == 0:
            c.create_oval(x - 3 * s, y - h - 4 * s, x + 3 * s, y - h + 2 * s, fill=pal["destaque"], outline="")
    else:  # sertao
        if i % 2:
            c.create_rectangle(x - 6 * s, y - 60 * s, x + 6 * s, y, fill="#2FBF6A", outline="#15663A")
            c.create_rectangle(x - 22 * s, y - 40 * s, x - 6 * s, y - 33 * s, fill="#2FBF6A", outline="")
            c.create_rectangle(x - 22 * s, y - 52 * s, x - 15 * s, y - 40 * s, fill="#2FBF6A", outline="")
        else:
            c.create_line(x, y, x, y - 110 * s, fill="#F2E7FF", width=max(1, 4 * s))
            for k in range(3):
                a = math.pi / 6 + k * 2.094
                c.create_line(x, y - 110 * s, x + 44 * s * math.cos(a), y - 110 * s + 44 * s * math.sin(a),
                              fill="#F2E7FF", width=max(1, 3 * s))


def outdoor(c, x, y, esc, texto, cor):
    """Painel de propaganda (outdoor) ao lado da pista."""
    s = esc
    if s < 0.12:
        return
    c.create_rectangle(x - 3 * s, y - 70 * s, x + 3 * s, y, fill="#444A66", outline="")
    c.create_rectangle(x - 48 * s, y - 110 * s, x + 48 * s, y - 64 * s, fill="#0B1030", outline=cor,
                       width=max(1, 2 * s))
    if s > 0.3:
        c.create_text(x, y - 87 * s, text=texto, fill=cor, font=_fonte(8.5 * s, True), width=int(88 * s))


def fundo_cidade(c, w, h, t=0.0):
    """Skyline neon + grade em perspectiva (tela inicial)."""
    ceu(c, w, h * 0.62, {"ceu_topo": "#05030F", "ceu_base": "#5A1A7A"}, 12)
    c.create_oval(w * 0.62, h * 0.12, w * 0.62 + 120, h * 0.12 + 120, fill="#FF5FD2", outline="")
    for k in range(5):
        c.create_rectangle(w * 0.62, h * 0.12 + 14 + k * 22, w * 0.62 + 120, h * 0.12 + 20 + k * 22,
                           fill="#5A1A7A", outline="")
    rng = random.Random(7)
    x = -10
    while x < w:
        bw = rng.randint(30, 72)
        bh = rng.randint(50, int(h * 0.38))
        c.create_rectangle(x, h * 0.62 - bh, x + bw, h * 0.62, fill="#0B0723", outline=COR["ciano"])
        for k in range(bh // 16):
            if rng.random() > 0.4:
                c.create_rectangle(x + 6, h * 0.62 - bh + 6 + k * 16, x + 12, h * 0.62 - bh + 11 + k * 16,
                                   fill=COR["amarelo"] if rng.random() > 0.5 else COR["magenta"], outline="")
        x += bw + rng.randint(2, 10)
    c.create_rectangle(0, h * 0.62, w, h, fill="#0A0620", outline="")
    for i in range(12):
        yy = h * 0.62 + (h * 0.38) * ((i + (t * 0.8) % 1.0) / 12.0) ** 2
        c.create_line(0, yy, w, yy, fill=COR["magenta"] if i % 2 else COR["ciano"])
    for i in range(-8, 9):
        c.create_line(w / 2 + i * 8, h * 0.62, w / 2 + i * w * 0.14, h, fill=COR["azul"])
