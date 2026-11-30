"""Sabatina Python: banco de perguntas em dados/desafios.json + regras de recompensa.

Regras (herdadas do projeto original e melhoradas):
  - Acerto no modo normal e pergunta ainda não recompensada -> ganha créditos.
  - Erro, modo prática ou pergunta já recompensada -> sem créditos.
  - O sorteio evita repetir perguntas já acertadas enquanto houver novas.
"""
import json
from dataclasses import dataclass
from pathlib import Path

from . import configuracoes as cfg

NIVEIS = ("Iniciante", "Intermediário", "Avançado")
ARQUIVO_PADRAO = cfg.PASTA_DADOS / "desafios.json"


def validar_questao(q):
    """True se a pergunta tem a estrutura esperada."""
    try:
        alts = q["alternativas"]
        return (isinstance(q["id"], str) and q["nivel"] in NIVEIS
                and isinstance(q["pergunta"], str) and q["pergunta"].strip() != ""
                and isinstance(alts, list) and len(alts) == 4
                and len(set(alts)) == 4
                and isinstance(q["resposta"], int) and 0 <= q["resposta"] < 4
                and isinstance(q["explicacao"], str)
                and isinstance(q["creditos"], int) and q["creditos"] > 0)
    except (KeyError, TypeError):
        return False


def carregar_banco(caminho=None):
    """Carrega e valida o banco. Perguntas inválidas são ignoradas."""
    caminho = Path(caminho) if caminho else ARQUIVO_PADRAO
    try:
        with caminho.open("r", encoding="utf-8") as f:
            bruto = json.load(f)
    except (OSError, ValueError):
        return []
    if not isinstance(bruto, list):
        return []
    vistos, banco = set(), []
    for q in bruto:
        if validar_questao(q) and q["id"] not in vistos:
            vistos.add(q["id"])
            banco.append(q)
    return banco


def sortear_questao(banco, concluidas, rng, nivel=None):
    """Sorteia uma pergunta. Devolve (pergunta, modo_pratica).

    Enquanto houver perguntas não concluídas (no nível pedido), sorteia entre elas.
    Se todas já foram concluídas, vira modo prática (sem créditos).
    """
    candidatas = [q for q in banco if nivel in (None, q["nivel"])]
    if not candidatas:
        return None, False
    novas = [q for q in candidatas if q["id"] not in concluidas]
    if novas:
        return rng.choice(novas), False
    return rng.choice(candidatas), True


@dataclass
class Apresentacao:
    """Pergunta com alternativas embaralhadas para exibir na tela."""
    questao: dict
    alternativas: list
    correta: int          # índice (já embaralhado) da alternativa correta


def preparar(questao, rng):
    alts = list(questao["alternativas"])
    certa = alts[questao["resposta"]]
    rng.shuffle(alts)
    return Apresentacao(questao, alts, alts.index(certa))


def responder(perfil, apresentacao, escolha, pratica=False):
    """Corrige a resposta e atualiza o perfil quando permitido.

    Devolve dict: acertou, creditos (ganhos agora), explicacao, recompensado.
    """
    q = apresentacao.questao
    acertou = (escolha == apresentacao.correta)
    ganhos = 0
    recompensado = False
    if not pratica:
        ja_concluida = q["id"] in perfil.desafios_concluidos
        perfil.registrar_desafio(q["id"], acertou)
        if acertou and not ja_concluida:
            ganhos = q["creditos"]
            perfil.ganhar(ganhos)
            recompensado = True
    return {"acertou": acertou, "creditos": ganhos, "explicacao": q["explicacao"],
            "recompensado": recompensado,
            "correta_texto": apresentacao.alternativas[apresentacao.correta]}


def progresso(banco, concluidas):
    ids = {q["id"] for q in banco}
    return len(ids.intersection(concluidas)), len(ids)
