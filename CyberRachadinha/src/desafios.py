"""Perguntas de Python e recompensas de créditos."""

import json
import random
from pathlib import Path


def carregar_perguntas(caminho=None):
    caminho = Path(caminho) if caminho else Path(__file__).resolve().parents[1] / "dados" / "perguntas.json"
    with caminho.open("r", encoding="utf-8") as arquivo:
        perguntas = json.load(arquivo)
    if not isinstance(perguntas, list) or not perguntas:
        raise ValueError("O banco de perguntas precisa conter ao menos uma questão.")
    for pergunta in perguntas:
        if not {"id", "pergunta", "alternativas", "resposta", "explicacao"} <= pergunta.keys():
            raise ValueError("Há uma pergunta com campos obrigatórios ausentes.")
    return perguntas


def sortear_pergunta(perguntas=None, rng=None):
    perguntas = perguntas or carregar_perguntas()
    return (rng or random).choice(perguntas)


def corrigir_resposta(pergunta, indice):
    """Devolve (acertou, créditos, explicação), sem alterar o perfil."""
    acertou = int(indice) == int(pergunta["resposta"])
    return acertou, 10 if acertou else 0, pergunta["explicacao"]
