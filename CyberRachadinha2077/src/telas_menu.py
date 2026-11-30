"""Telas de entrada: Início, Seleção de Personagem e Seleção de Pista."""
import math
import tkinter as tk
from tkinter import ttk

from . import arte, imagens, personagens, pistas
from . import configuracoes as cfg
from .tela_base import Tela
from .tema import COR, misturar

HUMOR = [
    "Dica: a pista termina em 2077. A obra termina em 2093.",
    "Dica: o Foro Privilegiado (escudo) protege de CPI, buraco e imposto.",
    "Dica: Promessa Eleitoral cumpre só 55% das vezes. É estatística de palanque.",
    "Dica: largar antes do verde afoga o motor. Paciência é uma virtude (e uma estratégia).",
    "Dica: o imposto cobra no máximo 1 crédito por batida. Foi 'reduzido'.",
    "Dica: PIX cai na hora. Raro, mas acontece. Só em 2077.",
    "Dica: Sabatina Python rende créditos. Mais honesto que muita sabatina por aí.",
    "Dica: troque de faixa com as setas ou A/D. O rival também desvia... às vezes.",
    "Dica: Nitro (N) e Turbo (T) são diferentes: um dura pouco e voa, o outro é constante.",
    "Dica: o Delação Premiada derruba o líder. Ficar na frente tem preço.",
]


def tamanho_canvas(canvas, largura_padrao, altura_padrao):
    """Tamanho real do canvas (ou o padrão antes da janela ser desenhada)."""
    w, h = canvas.winfo_width(), canvas.winfo_height()
    if w < 50:
        w = largura_padrao
    if h < 50:
        h = altura_padrao
    return w, h


# --------------------------------------------------------------------- Início
class TelaInicio(Tela):
    nome = "inicio"

    def construir(self):
        self.t = 0.0
        self.job = None
        self.canvas = tk.Canvas(self.frame, width=900, height=340, bg=COR["fundo"],
                                highlightthickness=0)
        self.canvas.pack(fill="x", padx=22, pady=(18, 10))
        botoes = ttk.Frame(self.frame)
        botoes.pack(fill="x", padx=22, pady=6)
        ttk.Button(botoes, text="CORRER AGORA", style="Acao.TButton",
                   command=lambda: self.app.mostrar("pistas")).pack(side="left", padx=(0, 10))
        ttk.Button(botoes, text="Escolher personagem",
                   command=lambda: self.app.mostrar("personagem")).pack(side="left", padx=4)
        ttk.Button(botoes, text="Loja de melhorias",
                   command=lambda: self.app.mostrar("loja")).pack(side="left", padx=4)
        ttk.Button(botoes, text="Sabatina Python",
                   command=lambda: self.app.mostrar("sabatina")).pack(side="left", padx=4)
        self.var_resumo = tk.StringVar()
        self.var_dica = tk.StringVar()
        ttk.Label(self.frame, textvariable=self.var_resumo, style="Sub.TLabel").pack(
            anchor="w", padx=24, pady=(14, 2))
        ttk.Label(self.frame, textvariable=self.var_dica, style="Suave.TLabel",
                  wraplength=860, justify="left").pack(anchor="w", padx=24)

    def ao_mostrar(self):
        p = self.app.perfil
        est = p.estatisticas
        rival = personagens.obter(personagens.rival_de(p.personagem))["nome"]
        self.var_resumo.set(
            f"{p.nome} ({personagens.obter(p.personagem)['nome']}) vs {rival}  •  "
            f"{est['vitorias']} vitórias em {est['corridas']} corridas")
        self.var_dica.set(self.app.rng.choice(HUMOR))
        self._animar()

    def ao_esconder(self):
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None

    def _animar(self):
        self._desenhar()
        self.t += 0.07
        self.job = self.root.after(70, self._animar)

    def _desenhar(self):
        c = self.canvas
        w, h = tamanho_canvas(c, 900, 340)
        c.delete("all")
        arte.fundo_cidade(c, w, h, self.t)
        p = self.app.perfil
        rival = personagens.rival_de(p.personagem)
        oscila = math.sin(self.t * 3)
        arte.kart_lateral(c, w * 0.70 + oscila * 6, h * 0.78, 0.8, rival, chama=True)
        arte.kart_lateral(c, w * 0.34 - oscila * 6, h * 0.92, 1.1, p.personagem, chama=True)
        c.create_text(w / 2 + 3, h * 0.16 + 3, text=cfg.TITULO, fill=COR["magenta"],
                      font=self.fontes["titulo_gg"])
        c.create_text(w / 2, h * 0.16, text=cfg.TITULO, fill=COR["ciano"],
                      font=self.fontes["titulo_gg"])
        c.create_text(w / 2, h * 0.30, text=cfg.SUBTITULO, fill=COR["amarelo"],
                      font=self.fontes["subtitulo"])


# ----------------------------------------------------------------- Personagem
ROTULOS_ATRIBUTOS = (("aceleracao", "Aceleração"), ("velocidade", "Velocidade"),
                     ("aderencia", "Aderência"), ("nitro", "Nitro"))


class TelaPersonagem(Tela):
    nome = "personagem"

    def construir(self):
        self.cabecalho("Escolha seu robô",
                       "Só existem dois competidores. Quem você não escolher vira seu rival.")
        linha = ttk.Frame(self.frame)
        linha.pack(fill="x", padx=22, pady=(0, 8))
        ttk.Label(linha, text="Nome do piloto:").pack(side="left")
        self.var_nome = tk.StringVar()
        ttk.Entry(linha, textvariable=self.var_nome, width=22).pack(side="left", padx=8)
        ttk.Button(linha, text="Salvar nome", command=self._salvar_nome).pack(side="left")
        self.var_msg = tk.StringVar()
        ttk.Label(linha, textvariable=self.var_msg, style="Ok.TLabel").pack(side="left", padx=12)

        cartas = ttk.Frame(self.frame)
        cartas.pack(fill="both", expand=True, padx=18, pady=3)
        cartas.columnconfigure(0, weight=1)
        cartas.columnconfigure(1, weight=1)
        cartas.rowconfigure(0, weight=1)
        imagens.limpar_cache()     # imagens pertencem a esta janela (root)
        self.area_cartas = cartas
        self.lado_imagem = None
        self.cartas = {}
        for i, pid in enumerate(personagens.IDS):
            self.cartas[pid] = self._criar_carta(cartas, pid, i)
        cartas.bind("<Configure>", self._redimensionar)

    def _criar_carta(self, pai, pid, coluna):
        p = personagens.obter(pid)
        carta = ttk.Frame(pai, style="Painel.TFrame", padding=9)
        carta.grid(row=0, column=coluna, padx=6, pady=3, sticky="nsew")
        # imagem do personagem (trocada por _redimensionar conforme o espaço da janela)
        imagem = tk.Label(carta, bg=COR["painel"], bd=0, highlightthickness=0,
                          fg=p["neon"], font=self.fontes["titulo_g"])
        imagem.pack()
        ttk.Label(carta, text=p["nome"].upper(), style="PainelTitulo.TLabel",
                  font=self.fontes["subtitulo"]).pack(anchor="w", pady=(4, 0))
        ttk.Label(carta, text=p["apelido"] + " • " + p["estilo"], style="PainelSuave.TLabel",
                  font=self.fontes["pequena"], wraplength=360).pack(anchor="w")
        ttk.Label(carta, text="“" + p["slogan"] + "”", style="Painel.TLabel",
                  font=self.fontes["pequena"], wraplength=360,
                  justify="left").pack(anchor="w", pady=(3, 1))
        ttk.Label(carta, text=p["descricao"], style="PainelSuave.TLabel",
                  font=self.fontes["pequena"], wraplength=360,
                  justify="left").pack(anchor="w", pady=(0, 3))
        for chave, rotulo in ROTULOS_ATRIBUTOS:
            linha = ttk.Frame(carta, style="Painel.TFrame")
            linha.pack(fill="x", pady=1)
            ttk.Label(linha, text=rotulo, style="Painel.TLabel", width=10,
                      font=self.fontes["pequena"]).pack(side="left")
            ttk.Progressbar(linha, maximum=10, value=p["atributos"][chave], length=150,
                            style="Ciano.Horizontal.TProgressbar").pack(side="left", padx=4)
            ttk.Label(linha, text=f"{p['atributos'][chave]:.1f}", style="Painel.TLabel",
                      font=self.fontes["pequena"]).pack(side="left")
        ttk.Label(carta, text=f"Passiva — {p['passiva_nome']}: {p['passiva_desc']}",
                  style="Painel.TLabel", font=self.fontes["pequena"], wraplength=360,
                  justify="left").pack(anchor="w", pady=(3, 4))
        botao = ttk.Button(carta, text="ESCOLHER " + p["nome"].upper(), style="Acao.TButton",
                           padding=(9, 4), command=lambda: self._escolher(pid))
        botao.pack(fill="x")
        return {"botao": botao, "imagem": imagem, "foto": None}

    def ao_mostrar(self):
        self.var_nome.set(self.app.perfil.nome)
        self._atualizar_selecao()
        self.lado_imagem = None
        self.root.after_idle(self._redimensionar)

    # Altura aproximada (px) de textos, atributos e botão de cada cartão.
    # A imagem fica limitada a 176 px para preservar espaço para o botão.
    ALTURA_TEXTO = 340
    TAMANHO_MAXIMO_IMAGEM = 176

    def _redimensionar(self, _evento=None):
        """Escolhe o maior PNG que cabe sem ocupar a tela toda (responsivo)."""
        largura = self.area_cartas.winfo_width()
        altura = self.area_cartas.winfo_height()
        disponivel = min(altura - self.ALTURA_TEXTO,
                         largura / 2 - 60,
                         self.TAMANHO_MAXIMO_IMAGEM)
        lado = imagens.escolher_tamanho(disponivel)
        if lado == self.lado_imagem:
            return
        self.lado_imagem = lado
        for pid, carta in self.cartas.items():
            foto = imagens.obter(self.root, pid, lado)
            carta["foto"] = foto            # guarda a referência (senão o Tk a apaga)
            if foto is not None:
                carta["imagem"].configure(image=foto, text="")
            else:
                carta["imagem"].configure(image="", text=personagens.obter(pid)["simbolo"])

    def _atualizar_selecao(self):
        atual = self.app.perfil.personagem
        for pid, carta in self.cartas.items():
            nome = personagens.obter(pid)["nome"].upper()
            if pid == atual:
                carta["botao"].configure(text="SELECIONADO: " + nome, state="disabled")
            else:
                carta["botao"].configure(text="ESCOLHER " + nome, state="normal")

    def _escolher(self, pid):
        self.app.perfil.personagem = pid
        self.app.salvar()
        self.app.atualizar_status()
        self._atualizar_selecao()
        rival = personagens.obter(personagens.rival_de(pid))["nome"]
        self.var_msg.set(f"Rival definido: {rival} (CPU)")

    def _salvar_nome(self):
        nome = self.var_nome.get().strip()[:20] or cfg.NOME_PILOTO_PADRAO
        self.app.perfil.nome = nome
        self.var_nome.set(nome)
        self.app.salvar()
        self.app.atualizar_status()
        self.var_msg.set("Nome salvo!")


# ---------------------------------------------------------------------- Pistas
def miniatura(c, w, h, pista):
    """Prévia da pista (céu + estrada em perspectiva) para o cartão."""
    pal = pista["paleta"]
    hor = h * 0.46
    arte.horizonte(c, w, hor, pista, deslocamento=300, t=1.0)
    c.create_rectangle(0, hor, w, h, fill=pal["chao"], outline="")
    c.create_polygon(w / 2 - 8, hor, w / 2 + 8, hor, w * 0.9, h, w * 0.1, h, fill=pal["estrada"],
                     outline="")
    c.create_line(w / 2 - 8, hor, w * 0.1, h, fill=pal["borda"], width=3)
    c.create_line(w / 2 + 8, hor, w * 0.9, h, fill=pal["borda"], width=3)
    for k in (-1, 1):
        c.create_line(w / 2 + k * 3, hor, w / 2 + k * w * 0.13, h, fill=pal["faixa"], dash=(6, 6))


class TelaPistas(Tela):
    nome = "pistas"

    def construir(self):
        self.cabecalho("Escolha a pista", "Cinco lugares do Brasil de 2077. Cada um com seus perigos.")
        barra = ttk.Frame(self.frame)
        barra.pack(fill="x", padx=22, pady=(0, 4))
        self.var_duelo = tk.StringVar()
        ttk.Label(barra, textvariable=self.var_duelo, style="Sub.TLabel").pack(side="left")
        ttk.Label(barra, text="Dificuldade:").pack(side="right", padx=(0, 6))
        self.var_dif = tk.StringVar()
        self.combo = ttk.Combobox(barra, textvariable=self.var_dif, state="readonly", width=10,
                                  values=[d["nome"] for d in cfg.DIFICULDADES.values()])
        self.combo.pack(side="right")
        self.combo.bind("<<ComboboxSelected>>", self._mudou_dificuldade)
        self.var_kart = tk.StringVar()
        ttk.Label(self.frame, textvariable=self.var_kart, style="Suave.TLabel").pack(
            anchor="w", padx=22, pady=(0, 6))

        grade = ttk.Frame(self.frame)
        grade.pack(fill="both", expand=True, padx=16)
        self.rotulos_tempo = {}
        for i, pista in enumerate(pistas.lista_pistas()):
            grade.columnconfigure(i % 3, weight=1)
            self._criar_cartao(grade, pista, i // 3, i % 3)

    def _criar_cartao(self, pai, pista, linha, coluna):
        cartao = ttk.Frame(pai, style="Painel.TFrame", padding=8)
        cartao.grid(row=linha, column=coluna, padx=6, pady=6, sticky="nsew")
        cv = tk.Canvas(cartao, width=270, height=104, bg=COR["painel"], highlightthickness=0)
        cv.pack()
        miniatura(cv, 270, 104, pista)
        ttk.Label(cartao, text=pista["nome"], style="PainelTitulo.TLabel",
                  font=self.fontes["subtitulo"]).pack(anchor="w", pady=(6, 0))
        ttk.Label(cartao, text=pista["local"] + " • " + pista["subtitulo"], style="PainelSuave.TLabel",
                  wraplength=270).pack(anchor="w")
        ttk.Label(cartao, text=pista["dica"], style="Painel.TLabel", wraplength=270,
                  justify="left").pack(anchor="w", pady=(4, 2))
        estrelas = "★" * pista["dificuldade"] + "☆" * (3 - pista["dificuldade"])
        info = ttk.Frame(cartao, style="Painel.TFrame")
        info.pack(fill="x")
        ttk.Label(info, text=f"{estrelas}  {pista['comprimento']} m", style="Painel.TLabel").pack(side="left")
        var = tk.StringVar()
        self.rotulos_tempo[pista["id"]] = var
        ttk.Label(info, textvariable=var, style="PainelSuave.TLabel").pack(side="right")
        ttk.Button(cartao, text="CORRER AQUI", style="Acao.TButton",
                   command=lambda pid=pista["id"]: self.app.iniciar_corrida(pid)).pack(fill="x", pady=(6, 0))

    def ao_mostrar(self):
        p = self.app.perfil
        eu = personagens.obter(p.personagem)["nome"]
        rival = personagens.obter(personagens.rival_de(p.personagem))["nome"]
        self.var_duelo.set(f"{eu}  VS  {rival} (CPU)")
        nome_dif = cfg.DIFICULDADES[self.app.config["dificuldade"]]["nome"]
        self.var_dif.set(nome_dif)
        inv, mel = p.inventario, p.melhorias
        self.var_kart.set(
            f"Seu kart: Nitro x{inv['nitro']} (+1 grátis) • Turbo x{inv['turbo']} • Escudo x{inv['escudo']}"
            f"  |  Motor {mel['motor']}  Pneus {mel['pneus']}  Tanque {mel['tanque']}")
        for pid, var in self.rotulos_tempo.items():
            melhor = p.melhores_tempos.get(pid)
            var.set("Recorde: " + (f"{melhor:.2f} s" if melhor else "--"))

    def _mudou_dificuldade(self, _evento=None):
        escolhido = self.var_dif.get()
        for chave, d in cfg.DIFICULDADES.items():
            if d["nome"] == escolhido:
                self.app.config["dificuldade"] = chave
        self.app.salvar()
