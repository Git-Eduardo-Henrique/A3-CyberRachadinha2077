"""Teclado: transforma eventos KeyPress/KeyRelease em "ações" do jogo.

Detalhe importante (ver PDF, slide do KeyRelease): em alguns sistemas (Linux/X11)
segurar uma tecla gera pares falsos de KeyRelease+KeyPress. Por isso a liberação
só vale depois de uma pequena folga sem novo KeyPress (`FOLGA_LIBERACAO`).
"""
import time

from . import configuracoes as cfg

FOLGA_LIBERACAO = 0.04  # segundos


class Teclado:
    def __init__(self, controles=None, relogio=time.perf_counter):
        self.controles = {k: [t.lower() for t in v]
                          for k, v in (controles or cfg.CONTROLES_PADRAO).items()}
        self.relogio = relogio
        self._pressionadas = set()
        self._soltas_em = {}   # tecla -> instante da liberação (pendente)

    def acao_da_tecla(self, keysym):
        keysym = str(keysym).lower()
        for acao, teclas in self.controles.items():
            if keysym in teclas:
                return acao
        return None

    def pressionar(self, keysym):
        """Registra KeyPress. Devolve (acao, novo) onde novo=False é auto-repeat."""
        tecla = str(keysym).lower()
        self._soltas_em.pop(tecla, None)
        novo = tecla not in self._pressionadas
        self._pressionadas.add(tecla)
        return self.acao_da_tecla(tecla), novo

    def soltar(self, keysym):
        """Registra KeyRelease (a liberação definitiva vem de `atualizar`)."""
        tecla = str(keysym).lower()
        if tecla in self._pressionadas:
            self._soltas_em[tecla] = self.relogio()

    def atualizar(self):
        """Confirma liberações antigas. Chame uma vez por quadro."""
        agora = self.relogio()
        for tecla, instante in list(self._soltas_em.items()):
            if agora - instante >= FOLGA_LIBERACAO:
                self._pressionadas.discard(tecla)
                del self._soltas_em[tecla]

    def segurando(self, acao):
        """True se alguma tecla da ação está pressionada."""
        return any(t in self._pressionadas for t in self.controles.get(acao, []))

    def limpar(self):
        self._pressionadas.clear()
        self._soltas_em.clear()
