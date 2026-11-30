"""Pontuação, recompensas e ranking."""
import datetime

from . import configuracoes as cfg
from . import pistas

LIMITE_BONUS_TEMPO = 600


def detalhar_pontos(resultado):
    """Calcula a pontuação de uma corrida e devolve o detalhamento.

    Retorna um dict com cada parcela e o total (int, nunca negativo).
    """
    base = {"vitoria": cfg.PONTOS_VITORIA, "empate": cfg.PONTOS_EMPATE,
            "derrota": cfg.PONTOS_DERROTA}[resultado.resultado]
    par = pistas.obter(resultado.pista_id)["tempo_par"]
    bonus_tempo = 0
    if resultado.tempo_jogador is not None:
        bonus_tempo = int(max(0.0, min(LIMITE_BONUS_TEMPO, (par - resultado.tempo_jogador) * 20)))
    bonus_desvios = resultado.desvios * 10
    bonus_pickups = resultado.pickups * 25
    perda_colisoes = resultado.colisoes * 40
    perda_largada = 100 if resultado.largada_falsa else 0
    mult = cfg.DIFICULDADES[resultado.dificuldade]["multiplicador_pontos"]
    subtotal = base + bonus_tempo + bonus_desvios + bonus_pickups - perda_colisoes - perda_largada
    total = max(0, int(round(subtotal * mult)))
    return {"base": base, "bonus_tempo": bonus_tempo, "bonus_desvios": bonus_desvios,
            "bonus_pickups": bonus_pickups, "perda_colisoes": perda_colisoes,
            "perda_largada": perda_largada, "multiplicador": mult, "total": total}


def calcular_pontos(resultado):
    return detalhar_pontos(resultado)["total"]


def recompensa_creditos(resultado):
    """Créditos pagos pela prova (sem contar PIX/imposto da pista)."""
    base = {"vitoria": cfg.RECOMPENSA_VITORIA, "empate": cfg.RECOMPENSA_EMPATE,
            "derrota": cfg.RECOMPENSA_DERROTA}[resultado.resultado]
    if resultado.resultado == "vitoria":
        base += cfg.DIFICULDADES[resultado.dificuldade]["bonus_creditos"]
    return base


# ------------------------------------------------------------------ ranking
def nova_entrada(nome, resultado, pontos):
    return {
        "nome": str(nome)[:20] or cfg.NOME_PILOTO_PADRAO,
        "personagem": resultado.personagem_id,
        "pista": resultado.pista_id,
        "resultado": resultado.resultado,
        "dificuldade": resultado.dificuldade,
        "tempo": None if resultado.tempo_jogador is None else round(resultado.tempo_jogador, 3),
        "pontos": int(pontos),
        "data": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
    }


def ordenar_ranking(ranking):
    """Mais pontos primeiro; em empate de pontos, menor tempo vence."""
    return sorted(ranking, key=lambda e: (-int(e.get("pontos", 0)),
                                          e.get("tempo") if e.get("tempo") is not None else 1e9))


def adicionar_ao_ranking(ranking, entrada, limite=cfg.LIMITE_RANKING):
    """Insere a entrada e devolve (novo_ranking, posicao_1_based_ou_None)."""
    novo = ordenar_ranking(list(ranking) + [entrada])[:limite]
    posicao = None
    for i, e in enumerate(novo):
        if e is entrada:
            posicao = i + 1
            break
    return novo, posicao


def filtrar_ranking(ranking, pista_id=None):
    dados = ordenar_ranking(ranking)
    if pista_id:
        dados = [e for e in dados if e.get("pista") == pista_id]
    return dados
