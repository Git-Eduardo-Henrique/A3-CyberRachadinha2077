"""Constantes globais, caminhos, dificuldades e controles do CyberRachadinha 2077.

Tudo que é "número mágico" do jogo fica aqui (ou nos módulos de domínio:
personagens, pistas, eventos, loja), para facilitar o balanceamento.
"""
from pathlib import Path

TITULO = "CyberRachadinha 2077"
SUBTITULO = "Brasil, ano 2077. A pista é longa, a promessa é curta."
VERSAO = "1.0.0"

RAIZ = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ / "dados"
PASTA_ASSETS = RAIZ / "assets"

# ----------------------------------------------------------------- corrida
NUM_FAIXAS = 3                  # faixas 0, 1 e 2 (esquerda, centro, direita)
TEMPO_CONTAGEM = 3.0            # segundos de semáforo (3, 2, 1, GO)
PENALIDADE_LARGADA_FALSA = 0.8  # segundos com o motor "afogado"
EMPATE_SEGUNDOS = 0.005         # diferença máxima para fotofinish empatado
PASSO_FISICA = 0.02             # passo máximo de simulação (s): evita "teleporte"
DT_MAXIMO = 0.1                 # limite do dt vindo da interface
INTERVALO_TICK_MS = 30          # after() da interface (~33 quadros por segundo)
MS_PARA_KMH = 3.6

# Dificuldades: multiplicadores aplicados à CPU (rival).
DIFICULDADES = {
    "facil": {
        "nome": "Fácil", "cpu_potencia": 0.93, "cpu_reacao": 0.55,
        "cpu_atraso_largada": (0.30, 0.60), "multiplicador_pontos": 0.8,
        "bonus_creditos": 0,
    },
    "normal": {
        "nome": "Normal", "cpu_potencia": 1.02, "cpu_reacao": 0.80,
        "cpu_atraso_largada": (0.15, 0.40), "multiplicador_pontos": 1.0,
        "bonus_creditos": 1,
    },
    "dificil": {
        "nome": "Difícil", "cpu_potencia": 1.07, "cpu_reacao": 0.93,
        "cpu_atraso_largada": (0.05, 0.25), "multiplicador_pontos": 1.3,
        "bonus_creditos": 3,
    },
}
DIFICULDADE_PADRAO = "normal"

# ---------------------------------------------------------------- controles
# Nomes de "keysym" do Tkinter (comparados em minúsculas).
CONTROLES_PADRAO = {
    "acelerar": ["space", "up", "w"],
    "freio": ["down", "s"],
    "esquerda": ["left", "a"],
    "direita": ["right", "d"],
    "nitro": ["n"],
    "turbo": ["t"],
    "pausar": ["p", "escape"],
    "reiniciar": ["r"],
}

# ----------------------------------------------------------------- economia
CREDITOS_INICIAIS = 5
RECOMPENSA_VITORIA = 6
RECOMPENSA_EMPATE = 4
RECOMPENSA_DERROTA = 2
PONTOS_VITORIA = 1000
PONTOS_EMPATE = 600
PONTOS_DERROTA = 300
LIMITE_RANKING = 20
LIMITE_HISTORICO = 30

CONFIG_PADRAO = {
    "dificuldade": DIFICULDADE_PADRAO,
    "aceleracao_automatica": False,
    "efeitos_visuais": True,
    "som": True,
}

NOME_PILOTO_PADRAO = "Piloto"
