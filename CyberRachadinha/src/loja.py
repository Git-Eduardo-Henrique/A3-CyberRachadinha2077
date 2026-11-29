"""Regras simples da oficina e dos consumíveis."""

ITENS = {
    "turbo": {"nome": "Turbo de promessa", "preco": 25, "maximo": 3, "campo": "turbo"},
    "nitro": {"nome": "Carga de nitro Pix", "preco": 20, "maximo": 3, "campo": "nitro"},
    "escudo": {"nome": "Escudo anti-burocracia", "preco": 15, "maximo": 5, "campo": "escudos"},
    "motor": {"nome": "Motor de comissão veloz", "preco": 35, "maximo": 3, "campo": "motor"},
}


def comprar(perfil, item_id):
    if item_id not in ITENS:
        raise ValueError("Item não encontrado na oficina.")
    item = ITENS[item_id]
    melhorias = perfil.setdefault("melhorias", {"turbo": 0, "nitro": 0, "escudos": 0, "motor": 0})
    campo = item["campo"]
    atual = int(melhorias.get(campo, 0))
    if atual >= item["maximo"]:
        return False, "Nível máximo atingido. A comissão encerrou a pauta."
    if int(perfil.get("creditos", 0)) < item["preco"]:
        return False, "Créditos insuficientes. O orçamento foi contingenciado."
    perfil["creditos"] -= item["preco"]
    melhorias[campo] = atual + 1
    return True, f"{item['nome']} adquirido!"
