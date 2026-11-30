"""As pistas do CyberRachadinha 2077: lugares e situações do Brasil de 2077.

Cada pista tem aparência (paleta + cenário desenhado no Canvas) e jogo
(comprimento, tempo-par e o peso de cada tipo de obstáculo).
"""
from dataclasses import dataclass

from . import eventos

PISTAS = {
    "sao_paulo": {
        "id": "sao_paulo",
        "nome": "Marginal Tietê 2077",
        "local": "São Paulo, SP",
        "subtitulo": "14 km de lentidão (a 300 km/h)",
        "descricao": ("A garoa é ácida, o trânsito é holográfico e o rodízio "
                      "agora vale para drones."),
        "dica": "Muito trânsito e imposto. Fique de olho nas faixas livres.",
        "dificuldade": 1,
        "comprimento": 1400,
        "tempo_par": 33.0,
        "cenario": "sao_paulo",
        "paleta": {"ceu_topo": "#0B0620", "ceu_base": "#7A1F6B", "estrada": "#23232F",
                   "borda": "#FF2BD6", "faixa": "#E8E8FF", "destaque": "#FF2BD6",
                   "chao": "#0E0A1E", "neon2": "#00F0FF"},
        "pesos": {"transito": 3.0, "buraco": 2.0, "imposto": 2.0, "burocracia": 1.0,
                  "obra": 1.0, "pix": 2.0, "promessa": 1.2, "turbo_pad": 1.5,
                  "escudo_pad": 0.6, "nitro_pad": 0.6},
        "intervalo": (40, 68),
        "frases": ["Rodízio de drones hoje: placas par e ímpar.",
                   "Paulista 2077: o MASP voa mas o vão continua livre."],
    },
    "brasilia": {
        "id": "brasilia",
        "nome": "Esplanada das Obras Eternas",
        "local": "Brasília, DF",
        "subtitulo": "Eixo Monumental de Promessas",
        "descricao": ("Aqui tudo é reta, mas cada reta tem uma CPI, um protocolo "
                      "e uma obra com 'previsão de entrega'."),
        "dica": "Obras, CPI e rachadinha. Procure o Foro Privilegiado (escudo).",
        "dificuldade": 2,
        "comprimento": 1500,
        "tempo_par": 35.0,
        "cenario": "brasilia",
        "paleta": {"ceu_topo": "#031A2B", "ceu_base": "#FF7A2F", "estrada": "#1F2733",
                   "borda": "#00F0FF", "faixa": "#FFF3D6", "destaque": "#FFD400",
                   "chao": "#07131F", "neon2": "#3DFF8A"},
        "pesos": {"obra": 3.0, "cpi": 2.0, "rachadinha": 2.0, "burocracia": 2.0,
                  "imposto": 1.5, "promessa": 2.0, "pix": 1.0, "escudo_pad": 1.2,
                  "turbo_pad": 1.0},
        "intervalo": (38, 64),
        "frases": ["Obra do Eixo: conclusão em 2093 (pela 7ª vez).",
                   "Plenário em sessão: ninguém sabe de nada."],
    },
    "rio": {
        "id": "rio",
        "nome": "Orla de Copacabana Neon",
        "local": "Rio de Janeiro, RJ",
        "subtitulo": "Calçadão, ressaca e drone de coco",
        "descricao": ("O Redentor ganhou LED, o calçadão ganhou turbo e a ressaca "
                      "continua cobrando pedágio."),
        "dica": "Ressacas empurram o kart de lado. Muitas faixas de turbo.",
        "dificuldade": 2,
        "comprimento": 1500,
        "tempo_par": 32.0,
        "cenario": "rio",
        "paleta": {"ceu_topo": "#2A0B4A", "ceu_base": "#FF5E7E", "estrada": "#2A2438",
                   "borda": "#FFE600", "faixa": "#FFF6E0", "destaque": "#00E5FF",
                   "chao": "#0A1B3D", "neon2": "#FFE600"},
        "pesos": {"mare": 2.5, "buraco": 1.5, "oleo": 1.5, "imposto": 1.0,
                  "pix": 2.0, "turbo_pad": 2.0, "promessa": 1.0, "superturbo": 0.4,
                  "nitro_pad": 0.7},
        "intervalo": (40, 66),
        "frases": ["Cristo LED: braços abertos, mãos na direção.",
                   "Drone de coco entregando água... e multa."],
    },
    "amazonia": {
        "id": "amazonia",
        "nome": "Transamazônica Quântica",
        "local": "Amazônia, AM/PA",
        "subtitulo": "A rodovia que nunca fica pronta",
        "descricao": ("Floresta de neon, rio bioluminescente e buracos com "
                      "história própria. A obra já virou patrimônio."),
        "dica": "Muitos buracos e toras. A pista pune quem não troca de faixa.",
        "dificuldade": 3,
        "comprimento": 1600,
        "tempo_par": 37.0,
        "cenario": "amazonia",
        "paleta": {"ceu_topo": "#021A14", "ceu_base": "#0E8F6B", "estrada": "#2A2118",
                   "borda": "#3DFF8A", "faixa": "#E6FFC8", "destaque": "#B6FF3D",
                   "chao": "#031109", "neon2": "#00F0FF"},
        "pesos": {"buraco": 3.0, "tora": 2.5, "obra": 1.5, "oleo": 1.0,
                  "rachadinha": 1.0, "pix": 1.5, "nitro_pad": 1.0,
                  "superturbo": 0.6, "escudo_pad": 0.8},
        "intervalo": (36, 60),
        "frases": ["Obra da Transamazônica: 98% pronta desde 1972.",
                   "Boto cor-de-rosa ciborgue avistado (não é obstáculo)."],
    },
    "sertao": {
        "id": "sertao",
        "nome": "Sertão 2077",
        "local": "Sertão Nordestino",
        "subtitulo": "Cangaço cibernético e vento de eólica",
        "descricao": ("Sol de 60 graus, torres eólicas gigantes e mandacaru "
                      "quântico. O asfalto derrete, o turbo não."),
        "dica": "Mandacarus e promessas. Muito turbo no caminho certo.",
        "dificuldade": 3,
        "comprimento": 1500,
        "tempo_par": 34.0,
        "cenario": "sertao",
        "paleta": {"ceu_topo": "#3A0F5C", "ceu_base": "#FFB347", "estrada": "#3A2B3F",
                   "borda": "#FF7A2F", "faixa": "#FFF0C8", "destaque": "#FFD400",
                   "chao": "#2A1236", "neon2": "#FF3DE0"},
        "pesos": {"cacto": 3.0, "buraco": 2.0, "oleo": 1.0, "burocracia": 1.0,
                  "rachadinha": 1.0, "imposto": 1.0, "pix": 1.5, "promessa": 2.0,
                  "turbo_pad": 1.5, "superturbo": 0.6},
        "intervalo": (38, 62),
        "frases": ["Calor de 60 °C: o asfalto virou café.",
                   "Torre eólica gigante: o vento paga imposto também."],
    },
}

ORDEM = ("sao_paulo", "brasilia", "rio", "amazonia", "sertao")


@dataclass
class Obstaculo:
    id: int
    tipo: str
    distancia: float   # metros desde a largada
    faixa: int         # 0, 1 ou 2


def obter(pista_id):
    return PISTAS[pista_id]


def lista_pistas():
    return [PISTAS[i] for i in ORDEM]


def _sortear_tipo(pesos, rng):
    total = sum(pesos.values())
    r = rng.uniform(0, total)
    acc = 0.0
    for tipo, peso in pesos.items():
        acc += peso
        if r <= acc:
            return tipo
    return next(iter(pesos))


def gerar_obstaculos(pista_id, rng, margem_inicio=120, margem_fim=90):
    """Gera os obstáculos da pista com sorteio.

    Garantia de justiça: em cada "linha" de obstáculos, pelo menos uma faixa
    fica livre de obstáculos NEGATIVOS, então sempre existe um desvio.
    """
    pista = obter(pista_id)
    comprimento = pista["comprimento"]
    gap_min, gap_max = pista["intervalo"]
    obstaculos = []
    d = float(margem_inicio)
    proximo_id = 0
    while d < comprimento - margem_fim:
        quantidade = 1 if rng.random() < 0.6 else 2
        faixas = rng.sample(range(3), quantidade)
        for faixa in faixas:
            tipo = _sortear_tipo(pista["pesos"], rng)
            obstaculos.append(Obstaculo(proximo_id, tipo, d + rng.uniform(-3, 3), faixa))
            proximo_id += 1
        d += rng.uniform(gap_min, gap_max)
    obstaculos.sort(key=lambda o: o.distancia)
    # garante pelo menos uma faixa sem negativos por linha (< 8 m de distância)
    _garantir_faixa_livre(obstaculos)
    return obstaculos


def _garantir_faixa_livre(obstaculos):
    i = 0
    while i < len(obstaculos):
        grupo = [obstaculos[i]]
        j = i + 1
        while j < len(obstaculos) and obstaculos[j].distancia - obstaculos[i].distancia < 8:
            grupo.append(obstaculos[j])
            j += 1
        ocupadas = {o.faixa for o in grupo if not eventos.eh_positivo(o.tipo)}
        if len(ocupadas) >= 3:  # pragmático: transforma um negativo em Pix
            for o in grupo:
                if not eventos.eh_positivo(o.tipo):
                    o.tipo = "pix"
                    break
        i = j


def tipos_da_pista(pista_id):
    return list(obter(pista_id)["pesos"])
