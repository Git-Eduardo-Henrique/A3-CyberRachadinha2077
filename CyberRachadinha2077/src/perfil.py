"""Perfil da jogadora/jogador: créditos, inventário, melhorias e estatísticas."""
import datetime

from . import configuracoes as cfg
from . import personagens, pistas

CONSUMIVEIS = ("nitro", "turbo", "escudo")
MELHORIAS = ("motor", "pneus", "tanque")
MAX_CONSUMIVEL = 3
MAX_NIVEL = 3


def _int_limitado(valor, minimo, maximo, padrao=0):
    try:
        return max(minimo, min(maximo, int(valor)))
    except (TypeError, ValueError):
        return padrao


def estatisticas_iniciais():
    return {"corridas": 0, "vitorias": 0, "derrotas": 0, "empates": 0,
            "pontos_totais": 0, "acertos": 0, "erros": 0,
            "creditos_ganhos_total": 0, "obstaculos_desviados": 0,
            "colisoes": 0, "pickups": 0}


class Perfil:
    """Dados persistentes do jogo (salvos em dados/perfil.json)."""

    def __init__(self):
        self.nome = cfg.NOME_PILOTO_PADRAO
        self.personagem = personagens.LULADROID
        self.pista = pistas.ORDEM[0]
        self.creditos = cfg.CREDITOS_INICIAIS
        self.inventario = {k: 0 for k in CONSUMIVEIS}
        self.melhorias = {k: 0 for k in MELHORIAS}
        self.estatisticas = estatisticas_iniciais()
        self.melhores_tempos = {}
        self.desafios_concluidos = []
        self.historico = []

    # ------------------------------------------------------- serialização
    def to_dict(self):
        return {
            "nome": self.nome, "personagem": self.personagem, "pista": self.pista,
            "creditos": self.creditos, "inventario": dict(self.inventario),
            "melhorias": dict(self.melhorias),
            "estatisticas": dict(self.estatisticas),
            "melhores_tempos": dict(self.melhores_tempos),
            "desafios_concluidos": list(self.desafios_concluidos),
            "historico": list(self.historico),
        }

    @classmethod
    def from_dict(cls, dados):
        """Cria um perfil a partir de um dict, corrigindo dados inválidos."""
        p = cls()
        if not isinstance(dados, dict):
            return p
        nome = str(dados.get("nome", "")).strip()[:20]
        p.nome = nome or cfg.NOME_PILOTO_PADRAO
        if dados.get("personagem") in personagens.IDS:
            p.personagem = dados["personagem"]
        if dados.get("pista") in pistas.PISTAS:
            p.pista = dados["pista"]
        p.creditos = _int_limitado(dados.get("creditos", cfg.CREDITOS_INICIAIS), 0, 10 ** 7,
                                   cfg.CREDITOS_INICIAIS)
        inv = dados.get("inventario") if isinstance(dados.get("inventario"), dict) else {}
        p.inventario = {k: _int_limitado(inv.get(k, 0), 0, MAX_CONSUMIVEL) for k in CONSUMIVEIS}
        mel = dados.get("melhorias") if isinstance(dados.get("melhorias"), dict) else {}
        p.melhorias = {k: _int_limitado(mel.get(k, 0), 0, MAX_NIVEL) for k in MELHORIAS}
        est = dados.get("estatisticas") if isinstance(dados.get("estatisticas"), dict) else {}
        p.estatisticas = {k: _int_limitado(est.get(k, 0), 0, 10 ** 9)
                          for k in estatisticas_iniciais()}
        mt = dados.get("melhores_tempos") if isinstance(dados.get("melhores_tempos"), dict) else {}
        p.melhores_tempos = {k: float(v) for k, v in mt.items()
                             if k in pistas.PISTAS and isinstance(v, (int, float)) and v > 0}
        dc = dados.get("desafios_concluidos")
        p.desafios_concluidos = [str(x) for x in dc] if isinstance(dc, list) else []
        h = dados.get("historico")
        p.historico = [x for x in h if isinstance(x, dict)][-cfg.LIMITE_HISTORICO:] \
            if isinstance(h, list) else []
        return p

    # ------------------------------------------------------------- ações
    def ganhar(self, valor):
        valor = int(valor)
        if valor > 0:
            self.creditos += valor
            self.estatisticas["creditos_ganhos_total"] += valor

    def gastar(self, valor):
        valor = int(valor)
        if valor < 0 or valor > self.creditos:
            return False
        self.creditos -= valor
        return True

    def registrar_desafio(self, desafio_id, acertou):
        if acertou:
            self.estatisticas["acertos"] += 1
            if desafio_id not in self.desafios_concluidos:
                self.desafios_concluidos.append(desafio_id)
        else:
            self.estatisticas["erros"] += 1

    def registrar_corrida(self, resultado, pontos, creditos_recompensa):
        """Atualiza créditos, estatísticas, inventário, melhor tempo e histórico.

        `resultado` é um corrida.Resultado. Devolve um dict de resumo.
        """
        est = self.estatisticas
        est["corridas"] += 1
        chave = {"vitoria": "vitorias", "derrota": "derrotas", "empate": "empates"}[resultado.resultado]
        est[chave] += 1
        est["pontos_totais"] += int(pontos)
        est["obstaculos_desviados"] += resultado.desvios
        est["colisoes"] += resultado.colisoes
        est["pickups"] += resultado.pickups
        # inventário: consome o que foi usado
        for item, qtd in resultado.consumidos.items():
            if item in self.inventario:
                self.inventario[item] = max(0, self.inventario[item] - int(qtd))
        # créditos: recompensa + PIX - impostos
        liquido = int(creditos_recompensa) + resultado.creditos_ganhos - resultado.creditos_perdidos
        if liquido >= 0:
            self.ganhar(liquido)
        else:
            self.creditos = max(0, self.creditos + liquido)
        novo_recorde = False
        if resultado.tempo_jogador is not None and resultado.resultado != "derrota":
            antigo = self.melhores_tempos.get(resultado.pista_id)
            if antigo is None or resultado.tempo_jogador < antigo:
                self.melhores_tempos[resultado.pista_id] = round(resultado.tempo_jogador, 3)
                novo_recorde = True
        self.historico.append({
            "data": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "pista": resultado.pista_id, "personagem": resultado.personagem_id,
            "resultado": resultado.resultado, "pontos": int(pontos),
            "tempo": None if resultado.tempo_jogador is None else round(resultado.tempo_jogador, 3),
        })
        self.historico = self.historico[-cfg.LIMITE_HISTORICO:]
        return {"liquido": liquido, "novo_recorde": novo_recorde}
