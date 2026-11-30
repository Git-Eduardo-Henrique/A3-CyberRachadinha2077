"""Leitura e gravação dos arquivos JSON em dados/.

- Gravação ATÔMICA: escreve num arquivo temporário e troca por `os.replace`,
  para nunca deixar um perfil pela metade se o jogo fechar no meio.
- Leitura TOLERANTE: arquivo ausente ou corrompido vira o valor padrão (o
  arquivo ruim é guardado como *.corrompido para você investigar).
"""
import json
import os
from pathlib import Path

from . import configuracoes as cfg
from .perfil import Perfil


def salvar_json(caminho, dados):
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_suffix(caminho.suffix + ".tmp")
    with temporario.open("w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temporario, caminho)


def carregar_json(caminho, padrao):
    caminho = Path(caminho)
    if not caminho.exists():
        return padrao
    try:
        with caminho.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        try:
            os.replace(caminho, caminho.with_suffix(caminho.suffix + ".corrompido"))
        except OSError:
            pass
        return padrao


class Repositorio:
    """Agrupa os arquivos persistentes: perfil, configurações e ranking."""

    def __init__(self, pasta=None):
        self.pasta = Path(pasta) if pasta else cfg.PASTA_DADOS
        self.arq_perfil = self.pasta / "perfil.json"
        self.arq_config = self.pasta / "configuracoes.json"
        self.arq_ranking = self.pasta / "ranking.json"

    # perfil -----------------------------------------------------------
    def carregar_perfil(self):
        return Perfil.from_dict(carregar_json(self.arq_perfil, {}))

    def salvar_perfil(self, perfil):
        salvar_json(self.arq_perfil, perfil.to_dict())

    def apagar_perfil(self):
        """Zera o progresso, mantendo uma cópia de segurança do perfil antigo."""
        if self.arq_perfil.exists():
            os.replace(self.arq_perfil, self.arq_perfil.with_suffix(".json.bak"))

    # configurações ------------------------------------------------------
    def carregar_config(self):
        bruto = carregar_json(self.arq_config, {})
        config = dict(cfg.CONFIG_PADRAO)
        if isinstance(bruto, dict):
            if bruto.get("dificuldade") in cfg.DIFICULDADES:
                config["dificuldade"] = bruto["dificuldade"]
            for chave in ("aceleracao_automatica", "efeitos_visuais", "som"):
                if isinstance(bruto.get(chave), bool):
                    config[chave] = bruto[chave]
        return config

    def salvar_config(self, config):
        salvar_json(self.arq_config, config)

    # ranking ----------------------------------------------------------
    def carregar_ranking(self):
        bruto = carregar_json(self.arq_ranking, [])
        if not isinstance(bruto, list):
            return []
        return [e for e in bruto if isinstance(e, dict) and "pontos" in e]

    def salvar_ranking(self, ranking):
        salvar_json(self.arq_ranking, ranking)
