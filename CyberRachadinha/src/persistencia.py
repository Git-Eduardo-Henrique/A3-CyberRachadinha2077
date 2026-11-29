"""Leitura e gravação resiliente do perfil e do histórico local."""

import json
import os
from pathlib import Path


PASTA_DADOS = Path(__file__).resolve().parents[1] / "dados"
PERFIL_PADRAO = {
    "versao": 1,
    "creditos": 50,
    "vitorias": 0,
    "derrotas": 0,
    "empates": 0,
    "melhorias": {"turbo": 0, "nitro": 0, "escudos": 0, "motor": 0},
    "personagem": "luladroid",
    "melhor_pontuacao": 0,
}


def _ler_json(caminho, padrao):
    caminho = Path(caminho)
    if not caminho.exists():
        return padrao
    try:
        with caminho.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        return dados if isinstance(dados, type(padrao)) else padrao
    except (OSError, json.JSONDecodeError):
        return padrao


def _gravar_json(caminho, dados):
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_suffix(caminho.suffix + ".tmp")
    with temporario.open("w", encoding="utf-8", newline="\n") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)
        arquivo.write("\n")
        arquivo.flush()
        os.fsync(arquivo.fileno())
    temporario.replace(caminho)


def carregar_perfil(caminho=None):
    dados = _ler_json(caminho or PASTA_DADOS / "perfil.json", dict(PERFIL_PADRAO))
    perfil = dict(PERFIL_PADRAO)
    perfil.update(dados)
    melhorias = dict(PERFIL_PADRAO["melhorias"])
    if isinstance(dados.get("melhorias"), dict):
        melhorias.update(dados["melhorias"])
    perfil["melhorias"] = melhorias
    return perfil


def salvar_perfil(perfil, caminho=None):
    _gravar_json(caminho or PASTA_DADOS / "perfil.json", perfil)


def carregar_historico(caminho=None):
    return _ler_json(caminho or PASTA_DADOS / "historico.json", [])


def salvar_resultado(perfil, resultado, caminho=None):
    perfil_path = Path(caminho) if caminho else PASTA_DADOS / "perfil.json"
    historico_path = perfil_path.with_name("historico.json")
    historico = _ler_json(historico_path, [])
    registro = dict(resultado)
    historico.append(registro)
    perfil["vitorias"] = int(perfil.get("vitorias", 0)) + (registro["resultado"] == "vitoria")
    perfil["derrotas"] = int(perfil.get("derrotas", 0)) + (registro["resultado"] == "derrota")
    perfil["empates"] = int(perfil.get("empates", 0)) + (registro["resultado"] == "empate")
    perfil["melhor_pontuacao"] = max(int(perfil.get("melhor_pontuacao", 0)), int(registro.get("pontuacao", 0)))
    _gravar_json(historico_path, historico)
    _gravar_json(perfil_path, perfil)
    return registro
