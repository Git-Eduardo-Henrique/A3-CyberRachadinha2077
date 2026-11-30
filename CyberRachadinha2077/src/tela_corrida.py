"""Tela da corrida (Canvas + after) e tela de resultado."""
import time
import tkinter as tk
from tkinter import messagebox, ttk

from . import configuracoes as cfg
from . import personagens, pistas
from .cena import CenaCorrida, formatar_tempo
from .tela_base import Tela
from .tema import COR

DURACAO_TOAST = 4.5
ATRASO_RESULTADO_MS = 1600


class TelaCorrida(Tela):
    nome = "corrida"

    def construir(self):
        self.canvas = tk.Canvas(self.frame, width=900, height=560, bg=COR["fundo"],
                                highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=(10, 4))
        barra = ttk.Frame(self.frame)
        barra.pack(fill="x", padx=10, pady=(0, 8))
        ttk.Label(barra, style="Suave.TLabel",
                  text="ESPAÇO/↑/W acelera • ←/→ ou A/D troca de faixa • ↓/S freia • N nitro • "
                       "T turbo • P/Esc pausa • R reinicia").pack(side="left")
        ttk.Button(barra, text="Abandonar", command=self._abandonar).pack(side="right")
        self.corrida = None
        self.cena = None
        self.job = None
        self.toasts = []
        self.fim_agendado = False
        self.ultimo = 0.0

    # ------------------------------------------------------------ ciclo
    def iniciar(self, corrida):
        self._parar()
        self.corrida = corrida
        self.toasts = []
        self.fim_agendado = False
        self.app.teclado.limpar()
        self.cena = CenaCorrida(self.fontes, self.app.config["efeitos_visuais"])
        self.ultimo = time.perf_counter()
        self.canvas.focus_set()   # o ESPAÇO não deve "clicar" em botões
        self._tick()

    def ao_esconder(self):
        self._parar()
        self.corrida = None

    def _parar(self):
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None

    def _tick(self):
        c = self.corrida
        if c is None:
            return
        teclado = self.app.teclado
        teclado.atualizar()
        if not c.pausada and c.estado != "encerrada":
            c.acelerar(teclado.segurando("acelerar"))
            c.freiar(teclado.segurando("freio"))
        agora = time.perf_counter()
        dt = min(cfg.DT_MAXIMO, max(0.001, agora - self.ultimo))
        self.ultimo = agora
        terminou = c.atualizar(dt)
        for m in c.drenar_mensagens():
            self.toasts.append([m.texto, m.tipo, DURACAO_TOAST])
        for t in self.toasts:
            t[2] -= dt
        self.toasts = [t for t in self.toasts if t[2] > 0][-4:]
        self._desenhar()
        if terminou:
            if not self.fim_agendado:
                self.fim_agendado = True
                self.app.tocar_vitoria(c.resultado())   # áudio de quem ganhou
                self.job = self.root.after(ATRASO_RESULTADO_MS, self._concluir)
            return
        self.job = self.root.after(cfg.INTERVALO_TICK_MS, self._tick)

    def _desenhar(self):
        c = self.canvas
        w, h = c.winfo_width(), c.winfo_height()
        if w < 100 or h < 100:
            w, h = 900, 560
        self.cena.desenhar(c, w, h, self.corrida, self.toasts, self.app.perfil.nome)

    def _concluir(self):
        corrida = self.corrida
        self.job = None
        if corrida is None:
            return
        self.app.finalizar_corrida(corrida)

    # ------------------------------------------------------------ teclado
    def tecla_press(self, keysym):
        c = self.corrida
        acao, novo = self.app.teclado.pressionar(keysym)
        if c is None or not novo or c.estado == "encerrada":
            return
        if acao == "pausar":
            c.pausar()
        elif acao == "reiniciar":
            self._reiniciar()
        elif c.pausada:
            return
        elif acao == "nitro":
            c.usar_nitro()
        elif acao == "turbo":
            c.usar_turbo()
        elif acao == "esquerda":
            c.mudar_faixa(-1)
        elif acao == "direita":
            c.mudar_faixa(1)

    def tecla_release(self, keysym):
        self.app.teclado.soltar(keysym)

    # ------------------------------------------------------------ botões
    def _reiniciar(self):
        c = self.corrida
        if c is None:
            return
        c.pausar(True)
        if messagebox.askyesno("Reiniciar", "Reiniciar a corrida? (nada é gasto ou ganho)"):
            self.app.iniciar_corrida(c.pista_id)
        else:
            c.pausar(False)
            self.ultimo = time.perf_counter()

    def _abandonar(self):
        c = self.corrida
        if c is None:
            return
        c.pausar(True)
        if messagebox.askyesno("Abandonar", "Abandonar a corrida? Você não ganha nem perde nada."):
            self._parar()
            self.app.mostrar("pistas")
        else:
            c.pausar(False)
            self.ultimo = time.perf_counter()


class TelaResultado(Tela):
    nome = "resultado"

    def construir(self):
        self.var_titulo = tk.StringVar()
        self.var_fala = tk.StringVar()
        self.var_corpo = tk.StringVar()
        self.lbl_titulo = ttk.Label(self.frame, textvariable=self.var_titulo, style="Titulo.TLabel",
                                    font=self.fontes["titulo_gg"])
        self.lbl_titulo.pack(anchor="w", padx=26, pady=(26, 0))
        ttk.Label(self.frame, textvariable=self.var_fala, style="Sub.TLabel", wraplength=860,
                  justify="left").pack(anchor="w", padx=28, pady=(0, 14))
        painel = ttk.Frame(self.frame, style="Painel.TFrame", padding=18)
        painel.pack(fill="x", padx=26)
        ttk.Label(painel, textvariable=self.var_corpo, style="Painel.TLabel", justify="left",
                  wraplength=840, font=self.fontes["mono"]).pack(anchor="w")
        botoes = ttk.Frame(self.frame)
        botoes.pack(fill="x", padx=26, pady=18)
        ttk.Button(botoes, text="CORRER DE NOVO", style="Acao.TButton",
                   command=lambda: self.app.iniciar_corrida(self.app.perfil.pista)).pack(side="left")
        for texto, destino in (("Outra pista", "pistas"), ("Loja", "loja"),
                               ("Sabatina Python", "sabatina"), ("Ranking", "ranking")):
            ttk.Button(botoes, text=texto, command=lambda d=destino: self.app.mostrar(d)).pack(
                side="left", padx=6)

    def exibir(self, info):
        res = info["resultado"]
        det = info["detalhes"]
        titulo, cor = {
            "vitoria": ("VITÓRIA!", COR["verde"]),
            "derrota": ("DERROTA", COR["vermelho"]),
            "empate": ("EMPATE NO FOTOFINISH", COR["amarelo"]),
        }[res.resultado]
        self.var_titulo.set(titulo)
        self.lbl_titulo.configure(foreground=cor)
        nome = personagens.obter(res.personagem_id)["nome"]
        self.var_fala.set(f"{nome}: “{info['fala']}”")
        rival = personagens.obter(res.rival_id)["nome"]
        pista = pistas.obter(res.pista_id)["nome"]
        linhas = [
            f"Pista: {pista}  •  Dificuldade: {cfg.DIFICULDADES[res.dificuldade]['nome']}",
            f"Seu tempo : {formatar_tempo(res.tempo_jogador)} s"
            + ("" if res.tempo_jogador is not None else "  (não cruzou a linha)"),
            f"{rival[:9]:<9} : {formatar_tempo(res.tempo_rival)} s"
            + ("" if res.tempo_rival is not None else "  (não cruzou a linha)"),
            "",
            f"Pontos  : base {det['base']} + tempo {det['bonus_tempo']} + desvios {det['bonus_desvios']}"
            f" + itens {det['bonus_pickups']} - colisões {det['perda_colisoes']}"
            f" - largada {det['perda_largada']}  x{det['multiplicador']} = {det['total']}",
            f"Desvios {res.desvios}  •  Colisões {res.colisoes}  •  Itens {res.pickups}",
            f"Créditos: prêmio +{info['recompensa']}  PIX +{res.creditos_ganhos}"
            f"  impostos -{res.creditos_perdidos}  =  {info['liquido']:+d}",
        ]
        if info["posicao_ranking"]:
            linhas.append(f"Ranking : você entrou na posição #{info['posicao_ranking']}!")
        else:
            linhas.append("Ranking : fora do top 20 desta vez.")
        if info["novo_recorde"]:
            linhas.append("NOVO RECORDE DA PISTA!")
        self.var_corpo.set("\n".join(linhas))
