"""Loja de melhorias: turbo, nitro e escudos (consumíveis) + upgrades fixos."""
from .perfil import MAX_CONSUMIVEL, MAX_NIVEL

# Consumíveis: levados para a próxima corrida e gastos ao usar.
CONSUMIVEIS = {
    "nitro": {
        "nome": "Nitro Pré-Sal", "preco": 3, "tecla": "N",
        "descricao": "+1 carga de nitro (aperte N): 40% mais velocidade máxima e "
                     "muita aceleração por alguns segundos.",
    },
    "turbo": {
        "nome": "Turbo Emenda", "preco": 4, "tecla": "T",
        "descricao": "+1 turbo (aperte T): 3 s de aceleração reforçada, aprovado "
                     "em regime de urgência.",
    },
    "escudo": {
        "nome": "Escudo Foro Privilegiado", "preco": 3, "tecla": "auto",
        "descricao": "Barra automaticamente o próximo obstáculo ruim "
                     "(imposto, CPI, buraco, obra...).",
    },
}

# Melhorias permanentes: preço de cada nível (nível 1, 2 e 3).
MELHORIAS = {
    "motor": {
        "nome": "Motor Fusão Fria", "precos": (8, 14, 22),
        "descricao": "+7% de aceleração e +3% de velocidade máxima por nível.",
    },
    "pneus": {
        "nome": "Pneus Antiderrapantes", "precos": (7, 12, 18),
        "descricao": "Troca de faixa mais rápida e penalidades menores por nível.",
    },
    "tanque": {
        "nome": "Tanque de Nitro Ampliado", "precos": (6, 11, 17),
        "descricao": "+0,45 s de duração do nitro por nível.",
    },
}


def preco_proximo_nivel(melhoria_id, nivel_atual):
    precos = MELHORIAS[melhoria_id]["precos"]
    return precos[nivel_atual] if nivel_atual < len(precos) else None


def comprar_consumivel(perfil, item_id):
    """Compra uma unidade. Devolve (ok, mensagem)."""
    if item_id not in CONSUMIVEIS:
        return False, "Item inválido."
    item = CONSUMIVEIS[item_id]
    if perfil.inventario[item_id] >= MAX_CONSUMIVEL:
        return False, f"Você já carrega o máximo de {item['nome']} ({MAX_CONSUMIVEL})."
    if perfil.creditos < item["preco"]:
        return False, "Créditos insuficientes. Responda a Sabatina Python ou corra mais!"
    perfil.gastar(item["preco"])
    perfil.inventario[item_id] += 1
    return True, f"{item['nome']} comprado! Estoque: {perfil.inventario[item_id]}."


def comprar_melhoria(perfil, melhoria_id):
    """Compra o próximo nível de uma melhoria. Devolve (ok, mensagem)."""
    if melhoria_id not in MELHORIAS:
        return False, "Melhoria inválida."
    info = MELHORIAS[melhoria_id]
    nivel = perfil.melhorias[melhoria_id]
    if nivel >= MAX_NIVEL:
        return False, f"{info['nome']} já está no nível máximo."
    preco = preco_proximo_nivel(melhoria_id, nivel)
    if perfil.creditos < preco:
        return False, "Créditos insuficientes para essa melhoria."
    perfil.gastar(preco)
    perfil.melhorias[melhoria_id] = nivel + 1
    return True, f"{info['nome']} agora no nível {nivel + 1}!"
