"""Os DOIS personagens do jogo. Não existem outros jogáveis nem rivais.

Quem você não escolhe vira o rival (CPU). São robôs-paródia fictícios: toda fala
é inventada para o jogo e as piadas pegam os dois lados com a mesma pontaria.
"""

LULADROID = "luladroid"
BOLSOTRON = "bolsotron"
IDS = (LULADROID, BOLSOTRON)

PERSONAGENS = {
    LULADROID: {
        "id": LULADROID,
        "nome": "Luladroid",
        "apelido": "O Barbudo Cromado",
        "estilo": "Vermelho estrela, carisma 100% reciclável",
        "slogan": "Prometo que esta pista termina no próximo mandato!",
        "descricao": ("Robô de barba de fibra óptica e discurso de 40 minutos. "
                      "Faz curva no improviso e culpa a pista anterior."),
        "passiva_nome": "Jogo de Cintura",
        "passiva_desc": "Penalidades de obstáculos duram 15% menos.",
        "cor": "#E5192E", "cor2": "#FFD400", "neon": "#FF5468", "simbolo": "★",
        "atributos": {"aceleracao": 8.0, "velocidade": 7.0,
                      "aderencia": 7.6, "nitro": 6.5},
        "penalidade_mult": 0.85,
        "nitro_mult": 1.0,
        "falas_largada": [
            "Companheiros e companheiras, acelerar é um direito!",
            "Largada! Eu não sabia que tinha semáforo.",
        ],
        "falas_vitoria": [
            "Venci! Foi a vitória do povo (e do meu motor de hidrogênio).",
            "Nunca antes nesta pista alguém ultrapassou tanto... segundo meu assessor.",
        ],
        "falas_derrota": [
            "Foi a pista que herdei do mandato anterior!",
            "Perdi, mas a maioria dos pneus me apoia.",
        ],
        "falas_batida": [
            "Esse buraco não é meu, é herança!",
            "Eu estava só estudando o asfalto.",
        ],
    },
    BOLSOTRON: {
        "id": BOLSOTRON,
        "nome": "BolsoTron",
        "apelido": "O Mito Motorizado",
        "estilo": "Verde e amarelo, patriotismo com 8 cilindros",
        "slogan": "Acelera, Brasil! Quem freia é suspeito!",
        "descricao": ("Robô de farda camuflada e microfone embutido no capacete. "
                      "Faz motociata de um robô só e jura que a curva era fake."),
        "passiva_nome": "Motociata",
        "passiva_desc": "O nitro dura 25% mais.",
        "cor": "#1FA84F", "cor2": "#FFD400", "neon": "#3DFF8A", "simbolo": "B",
        "atributos": {"aceleracao": 6.8, "velocidade": 7.5,
                      "aderencia": 6.6, "nitro": 7.4},
        "penalidade_mult": 1.0,
        "nitro_mult": 1.25,
        "falas_largada": [
            "Deus, pátria e quatro rodas! Vamos!",
            "Motociata iniciada. Convidados: eu mesmo.",
        ],
        "falas_vitoria": [
            "Ganhei! Quem duvidou pode reclamar com o capacete.",
            "Vitória! E sem gastar um litro de combustível público.",
        ],
        "falas_derrota": [
            "Fake news! Esse cronômetro foi adulterado!",
            "Perdi porque o asfalto era torto. De que lado? Sei lá, tava de lado.",
        ],
        "falas_batida": [
            "Não bati! O muro apareceu na minha frente.",
            "Isso foi só uma manobra radical (involuntária).",
        ],
    },
}


def obter(personagem_id):
    """Devolve o dicionário do personagem (levanta KeyError se for inválido)."""
    return PERSONAGENS[personagem_id]


def rival_de(personagem_id):
    """O rival é sempre o outro dos dois personagens."""
    if personagem_id not in PERSONAGENS:
        raise KeyError(personagem_id)
    return BOLSOTRON if personagem_id == LULADROID else LULADROID


def atributos_fisicos(personagem_id, melhorias=None):
    """Converte atributos (0-10) + melhorias da loja em grandezas físicas.

    Retorna: accel (m/s²), vmax (m/s), lane_rate (faixas/s),
    nitro_dur (s) e penalidade_mult (<1 reduz penalidades).
    """
    p = obter(personagem_id)
    melhorias = melhorias or {}
    motor = max(0, min(3, int(melhorias.get("motor", 0))))
    pneus = max(0, min(3, int(melhorias.get("pneus", 0))))
    tanque = max(0, min(3, int(melhorias.get("tanque", 0))))
    a = p["atributos"]
    accel = (9.0 + a["aceleracao"] * 1.1) * (1 + 0.07 * motor)
    vmax = (38.0 + a["velocidade"] * 2.4) * (1 + 0.03 * motor)
    lane_rate = 3.2 + (a["aderencia"] + pneus * 0.8) * 0.25
    nitro_dur = (2.0 + a["nitro"] * 0.12 + tanque * 0.45) * p["nitro_mult"]
    penal = p["penalidade_mult"] * (1 - 0.06 * pneus)
    return {"accel": accel, "vmax": vmax, "lane_rate": lane_rate,
            "nitro_dur": nitro_dur, "penalidade_mult": penal}


def fala_aleatoria(personagem_id, tipo, rng):
    """Sorteia uma fala ('largada', 'vitoria', 'derrota' ou 'batida')."""
    return rng.choice(obter(personagem_id)["falas_" + tipo])


assert set(PERSONAGENS) == set(IDS) and len(IDS) == 2, "O jogo tem só 2 personagens"
