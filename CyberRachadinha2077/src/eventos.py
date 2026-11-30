"""Obstáculos de pista e eventos aleatórios do CyberRachadinha 2077.

Os tipos preservam o que já existia no projeto original (turbo, pane, óleo,
buraco, superturbo) e acrescentam sátiras brasileiras: promessas eleitorais,
impostos, rachadinha, CPI, Pix, burocracia e obras intermináveis.

Efeitos de um obstáculo (chaves opcionais do dicionário "efeito"):
    vel_mult   multiplica a velocidade atual (0.5 = perde metade)
    stun       segundos sem conseguir acelerar (pane)
    deriva     True: o kart escorrega para uma faixa vizinha
    creditos   variação de créditos (ex.: -1 de imposto, +1 de Pix)
    boost      (segundos, multiplicador de velocidade máxima)
    escudo     cargas de escudo ganhas
    nitro      cargas de nitro ganhas
    cancela_nitro  True: o nitro ativo é desviado (rachadinha)
"""

# forma: tipo de desenho usado em arte.py
TIPOS = {
    # ------------------------------------------------------------ negativos
    "buraco": {
        "nome": "Buraco Histórico", "rotulo": "BURACO", "positivo": False,
        "cor": "#1A1A22", "forma": "buraco",
        "efeito": {"vel_mult": 0.55, "stun": 0.3},
        "mensagens": [
            "Buraco prometido em 2003, entregue em 2077!",
            "Esse buraco já tem CNPJ e herdeiros.",
        ],
    },
    "oleo": {
        "nome": "Petróleo do Pré-Sal", "rotulo": "ÓLEO", "positivo": False,
        "cor": "#2B1B4D", "forma": "oleo",
        "efeito": {"vel_mult": 0.8, "deriva": True},
        "mensagens": [
            "Derrapou no Pré-Sal! A riqueza é de todos; a derrapagem, sua.",
            "Óleo na pista! O royalty escorregou até você.",
        ],
    },
    "obra": {
        "nome": "Obra Inacabada", "rotulo": "OBRA", "positivo": False,
        "cor": "#FF8A00", "forma": "obra",
        "efeito": {"vel_mult": 0.35, "stun": 0.6},
        "mensagens": [
            "Obra do viaduto: inauguração prevista para 2093.",
            "Placa da obra: 'Desculpe o transtorno'. Desde 2031.",
        ],
    },
    "burocracia": {
        "nome": "Fila do Protocolo", "rotulo": "PROTOCOLO", "positivo": False,
        "cor": "#9AA4B8", "forma": "burocracia",
        "efeito": {"stun": 1.6},
        "mensagens": [
            "Senha 9.999.999. Volte amanhã com firma reconhecida!",
            "Faltou o carimbo do carimbo. Pane burocrática!",
        ],
    },
    "imposto": {
        "nome": "Pedágio Fiscal", "rotulo": "IMPOSTO", "positivo": False,
        "cor": "#FFC400", "forma": "imposto",
        "efeito": {"vel_mult": 0.85, "creditos": -1},
        "mensagens": [
            "Imposto sobre o imposto do imposto: -1 crédito!",
            "Taxa de existência veicular cobrada. -1 crédito.",
        ],
    },
    "cpi": {
        "nome": "CPI Ambulante", "rotulo": "CPI", "positivo": False,
        "cor": "#5CE1FF", "forma": "cpi",
        "efeito": {"vel_mult": 0.5, "stun": 0.5},
        "mensagens": [
            "Convocado pela CPI! Você 'não se recorda' de nada.",
            "Holofotes da CPI! Silêncio e freada obrigatórios.",
        ],
    },
    "rachadinha": {
        "nome": "Rachadinha no Tanque", "rotulo": "RACHADINHA", "positivo": False,
        "cor": "#C86BFF", "forma": "rachadinha",
        "efeito": {"vel_mult": 0.6, "cancela_nitro": True},
        "mensagens": [
            "Rachadinha! Alguém desviou parte da sua velocidade.",
            "Seu tanque foi dividido em 'quotas'. Sobrou pouco.",
        ],
    },
    "transito": {
        "nome": "Marginal Engarrafada", "rotulo": "TRÂNSITO", "positivo": False,
        "cor": "#FF4D4D", "forma": "transito",
        "efeito": {"vel_mult": 0.4, "stun": 0.5},
        "mensagens": [
            "Marginal: 14 km de lentidão (de novo).",
            "Trânsito parado! O GPS pediu perdão.",
        ],
    },
    "mare": {
        "nome": "Ressaca no Calçadão", "rotulo": "RESSACA", "positivo": False,
        "cor": "#2DB7FF", "forma": "mare",
        "efeito": {"vel_mult": 0.75, "deriva": True},
        "mensagens": [
            "Ressaca no calçadão! A onda levou seu kart pro lado.",
            "Onda holográfica! Pegou jacaré de kart.",
        ],
    },
    "tora": {
        "nome": "Tora Holográfica", "rotulo": "TORA", "positivo": False,
        "cor": "#8B5A2B", "forma": "tora",
        "efeito": {"vel_mult": 0.4, "stun": 0.7},
        "mensagens": [
            "Tora no meio da Transamazônica! Ninguém viu de onde veio.",
            "Árvore holográfica na pista. A fiscalização 'não percebeu'.",
        ],
    },
    "cacto": {
        "nome": "Mandacaru Quântico", "rotulo": "MANDACARU", "positivo": False,
        "cor": "#2FBF6A", "forma": "cacto",
        "efeito": {"vel_mult": 0.5, "stun": 0.5},
        "mensagens": [
            "Mandacaru quântico: está e não está na pista ao mesmo tempo.",
            "Espinho! O sertão tem sempre um recado.",
        ],
    },
    # ------------------------------------------------------------ positivos
    "pix": {
        "nome": "PIX Instantâneo", "rotulo": "PIX", "positivo": True,
        "cor": "#32F5C8", "forma": "pix",
        "efeito": {"creditos": 1},
        "mensagens": [
            "PIX caiu! +1 crédito (origem: duvidosa, mas cai).",
            "PIX na conta! +1 crédito, taxa de R$ 0,00.",
        ],
    },
    "promessa": {
        "nome": "Promessa Eleitoral", "rotulo": "PROMESSA", "positivo": True,
        "cor": "#FFE600", "forma": "promessa",
        # sorteio: chance de a promessa ser cumprida
        "chance_cumprir": 0.55,
        "efeito": {"boost": (1.8, 1.45)},
        "efeito_descumprida": {"vel_mult": 0.95},
        "mensagens": ["Promessa cumprida! (um milagre, aproveite)."],
        "mensagens_descumprida": [
            "Era só promessa de palanque. Nada aconteceu.",
            "Promessa descumprida! Surpresa zero.",
        ],
    },
    "turbo_pad": {
        "nome": "Emenda Turbinada", "rotulo": "TURBO", "positivo": True,
        "cor": "#FF9A1F", "forma": "turbo",
        "efeito": {"boost": (2.2, 1.35)},
        "mensagens": [
            "Emenda aprovada em votação relâmpago! TURBO!",
            "Aprovado em regime de urgência: turbo liberado!",
        ],
    },
    "superturbo": {
        "nome": "SUPERTURBO Pré-Sal", "rotulo": "SUPER", "positivo": True,
        "cor": "#FF3DE0", "forma": "superturbo",
        "efeito": {"boost": (3.5, 1.7)},
        "mensagens": [
            "SUPERTURBO do Pré-Sal! Dessa vez o dinheiro chegou na pista!",
        ],
    },
    "escudo_pad": {
        "nome": "Foro Privilegiado", "rotulo": "FORO", "positivo": True,
        "cor": "#7DA8FF", "forma": "escudo",
        "efeito": {"escudo": 1},
        "mensagens": [
            "Foro privilegiado ativado: o próximo obstáculo não te alcança!",
        ],
    },
    "nitro_pad": {
        "nome": "Auxílio-Nitro", "rotulo": "NITRO", "positivo": True,
        "cor": "#00E5FF", "forma": "nitro",
        "efeito": {"nitro": 1},
        "mensagens": [
            "Auxílio-Nitro liberado! +1 carga (sujeito a bloqueio judicial).",
        ],
    },
}


def eh_positivo(tipo_id):
    return TIPOS[tipo_id]["positivo"]


# ---------------------------------------------------------------------------
# Eventos aleatórios globais (sorteados durante a corrida)
# alvo: "ambos", "aleatorio", "lider", "jogador"
# ---------------------------------------------------------------------------
EVENTOS_ALEATORIOS = {
    "combustivel": {
        "nome": "Reajuste do Combustível",
        "mensagem": "Reajuste do combustível! O litro subiu e os dois pisam mais leve.",
        "alvo": "ambos", "mod": {"vmax": 0.92, "accel": 1.0, "duracao": 5.0},
        "visual": None, "tipo": "ruim",
    },
    "apagao": {
        "nome": "Apagão Cibernético",
        "mensagem": "APAGÃO! A pista ficou no escuro. A culpa é do 'sistema'.",
        "alvo": "ambos", "mod": None, "duracao_visual": 4.0,
        "visual": "apagao", "tipo": "info",
    },
    "live": {
        "nome": "Live do Candidato",
        "mensagem": "Live bombou! Engajamento virou velocidade para um dos pilotos.",
        "alvo": "aleatorio", "mod": {"vmax": 1.2, "accel": 1.6, "duracao": 2.5},
        "visual": None, "tipo": "bom",
    },
    "delacao": {
        "nome": "Delação Premiada",
        "mensagem": "Delação premiada! Alguém entregou o líder e ele freou na hora.",
        "alvo": "lider", "mod": {"vmax": 0.8, "accel": 0.8, "duracao": 2.5},
        "visual": None, "tipo": "info",
    },
    "debate": {
        "nome": "Debate Presidencial",
        "mensagem": "Debate! O mediador cortou os dois microfones e os dois pisaram no freio.",
        "alvo": "ambos", "mod": {"vmax": 0.85, "accel": 0.85, "duracao": 2.0},
        "visual": None, "tipo": "info",
    },
    "fakenews": {
        "nome": "Chuva de Fake News",
        "mensagem": "Chuva de fake news! Está tudo bagunçado, mas o asfalto continua real.",
        "alvo": "ambos", "mod": None, "duracao_visual": 4.0,
        "visual": "fakenews", "tipo": "info",
    },
    "pixsorte": {
        "nome": "PIX da Sorte",
        "mensagem": "PIX da sorte! Um dos pilotos recebeu uma gorjeta do universo.",
        "alvo": "aleatorio", "mod": {"vmax": 1.1, "accel": 1.3, "duracao": 2.0},
        "visual": None, "tipo": "bom", "creditos": 1,
    },
}
