"""Janela principal do CyberRachadinha 2077 (Tkinter + ttk + Canvas).

GameApp monta a estrutura (menu lateral + área de conteúdo), guarda o estado
compartilhado (perfil, configurações, ranking) e coordena a navegação.
As regras de jogo ficam nos módulos de lógica (corrida.py, loja.py, ...).
"""
import random
import tkinter as tk
from tkinter import ttk

from . import arte, corrida as motor, desafios, pistas, pontuacao, personagens, tema
from . import configuracoes as cfg
from .audio import Som
from .entrada import Teclado
from .persistencia import Repositorio
from .tela_corrida import TelaCorrida, TelaResultado
from .telas_menu import TelaInicio, TelaPersonagem, TelaPistas
from .telas_progresso import TelaConfig, TelaLoja, TelaRanking, TelaSabatina

NAVEGACAO = (
    ("inicio", "Início"),
    ("personagem", "Personagem"),
    ("pistas", "Correr"),
    ("loja", "Loja de Melhorias"),
    ("sabatina", "Sabatina Python"),
    ("ranking", "Ranking e Estatísticas"),
    ("config", "Configurações"),
)


class GameApp:
    def __init__(self, root, repositorio=None, rng=None):
        self.root = root
        self.repo = repositorio or Repositorio()
        self.rng = rng or random.Random()
        self.perfil = self.repo.carregar_perfil()
        self.config = self.repo.carregar_config()
        self.ranking = self.repo.carregar_ranking()
        self.banco = desafios.carregar_banco()
        self.teclado = Teclado()
        self.som = Som(ativo=self.config.get("som", True))

        self.fontes = tema.criar_fontes(root)
        tema.configurar_estilos(root, self.fontes)
        arte.configurar(self.fontes)

        root.title(cfg.TITULO)
        # Ajusta a janela ao espaço real do monitor. A geometria fixa anterior
        # podia deixar a parte inferior das telas inacessível em notebooks.
        largura_tela = root.winfo_screenwidth()
        altura_tela = root.winfo_screenheight()
        largura_janela = min(1200, max(760, largura_tela - 60))
        altura_janela = min(780, max(540, altura_tela - 80))
        root.geometry(f"{largura_janela}x{altura_janela}")
        root.minsize(min(900, largura_janela), min(600, altura_janela))

        self.telas = {}
        self.tela_atual = None
        self.var_creditos = tk.StringVar()
        self.var_pontos = tk.StringVar()
        self.var_piloto = tk.StringVar()
        self.botoes_nav = {}
        self._construir_estrutura()
        self._criar_telas()

        root.bind("<KeyPress>", self._tecla_press)
        root.bind("<KeyRelease>", self._tecla_release)
        root.protocol("WM_DELETE_WINDOW", self.sair)
        self.atualizar_status()
        self.mostrar("inicio")

    # ---------------------------------------------------------- estrutura
    def _construir_estrutura(self):
        casca = ttk.Frame(self.root)
        casca.pack(fill="both", expand=True)
        self.lateral = ttk.Frame(casca, style="Lateral.TFrame", width=230)
        self.lateral.pack(side="left", fill="y")
        self.lateral.pack_propagate(False)
        self.area = ttk.Frame(casca)
        self.area.pack(side="left", fill="both", expand=True)

        logo = tk.Canvas(self.lateral, width=230, height=96, bg=tema.COR["preto"],
                         highlightthickness=0)
        logo.pack(fill="x")
        logo.create_text(16, 30, text="CyberRachadinha", fill=tema.COR["ciano"],
                         font=(self.fontes["titulo"][0], 15, "bold"), anchor="w")
        logo.create_text(16, 64, text="2077", fill=tema.COR["magenta"],
                         font=self.fontes["titulo_g"], anchor="w")
        logo.create_text(214, 66, text="BR", fill=tema.COR["amarelo"],
                         font=self.fontes["subtitulo"], anchor="e")

        status = ttk.Frame(self.lateral, style="Lateral.TFrame")
        status.pack(fill="x", padx=14, pady=(2, 10))
        ttk.Label(status, textvariable=self.var_creditos, style="Ouro.TLabel").pack(anchor="w")
        ttk.Label(status, textvariable=self.var_pontos, style="Lateral.TLabel").pack(anchor="w")
        ttk.Label(status, textvariable=self.var_piloto, style="Lateral.TLabel").pack(anchor="w")

        for chave, texto in NAVEGACAO:
            b = ttk.Button(self.lateral, text=texto, style="Nav.TButton",
                           command=lambda k=chave: self.mostrar(k))
            b.pack(fill="x", padx=8, pady=1)
            self.botoes_nav[chave] = b
        ttk.Button(self.lateral, text="Sair", style="Nav.TButton",
                   command=self.sair).pack(side="bottom", fill="x", padx=8, pady=10)
        ttk.Label(self.lateral, text="Paródia fictícia.\nPiadas para os dois lados.",
                  style="Lateral.TLabel", justify="left").pack(side="bottom", padx=14, pady=4)

    def _criar_telas(self):
        classes = {
            "inicio": TelaInicio, "personagem": TelaPersonagem, "pistas": TelaPistas,
            "corrida": TelaCorrida, "resultado": TelaResultado, "loja": TelaLoja,
            "sabatina": TelaSabatina, "ranking": TelaRanking, "config": TelaConfig,
        }
        for nome, cls in classes.items():
            self.telas[nome] = cls(self, self.area)

    # ---------------------------------------------------------- navegação
    def mostrar(self, nome):
        if nome not in self.telas:
            raise KeyError(nome)
        if self.tela_atual is not None:
            self.telas[self.tela_atual].ao_esconder()
            self.telas[self.tela_atual].frame.pack_forget()
        self.tela_atual = nome
        tela = self.telas[nome]
        tela.frame.pack(fill="both", expand=True)
        em_corrida = nome == "corrida"
        for chave, b in self.botoes_nav.items():
            b.configure(state="disabled" if em_corrida else "normal",
                        style="NavAtivo.TButton" if chave == nome else "Nav.TButton")
        self.atualizar_status()
        tela.ao_mostrar()

    def atualizar_status(self):
        self.var_creditos.set(f"CRÉDITOS: {self.perfil.creditos}")
        self.var_pontos.set(f"PONTOS: {self.perfil.estatisticas['pontos_totais']}")
        p = personagens.obter(self.perfil.personagem)
        self.var_piloto.set(f"{self.perfil.nome} • {p['nome']}")

    def salvar(self):
        self.repo.salvar_perfil(self.perfil)
        self.repo.salvar_config(self.config)

    # ---------------------------------------------------------- teclado
    def _tecla_press(self, evento):
        if self.tela_atual:
            self.telas[self.tela_atual].tecla_press(evento.keysym)

    def _tecla_release(self, evento):
        if self.tela_atual:
            self.telas[self.tela_atual].tecla_release(evento.keysym)

    # ---------------------------------------------------------- corrida
    def iniciar_corrida(self, pista_id=None):
        self.som.parar()
        pista_id = pista_id or self.perfil.pista
        if pista_id not in pistas.PISTAS:
            pista_id = pistas.ORDEM[0]
        self.perfil.pista = pista_id
        c = motor.Corrida(
            pista_id, self.perfil.personagem, self.config["dificuldade"],
            melhorias=self.perfil.melhorias, inventario=self.perfil.inventario,
            rng=self.rng, aceleracao_automatica=self.config["aceleracao_automatica"],
            creditos_disponiveis=self.perfil.creditos)
        self.mostrar("corrida")
        self.telas["corrida"].iniciar(c)

    def finalizar_corrida(self, corrida):
        """Aplica o resultado ao perfil, ao ranking e ao arquivo JSON."""
        res = corrida.resultado()
        detalhes = pontuacao.detalhar_pontos(res)
        recompensa = pontuacao.recompensa_creditos(res)
        resumo = self.perfil.registrar_corrida(res, detalhes["total"], recompensa)
        entrada = pontuacao.nova_entrada(self.perfil.nome, res, detalhes["total"])
        self.ranking, posicao = pontuacao.adicionar_ao_ranking(self.ranking, entrada)
        self.repo.salvar_ranking(self.ranking)
        self.salvar()
        chave_fala = {"vitoria": "vitoria", "derrota": "derrota", "empate": "vitoria"}[res.resultado]
        fala = personagens.fala_aleatoria(res.personagem_id, chave_fala, self.rng)
        info = {"resultado": res, "detalhes": detalhes, "recompensa": recompensa,
                "liquido": resumo["liquido"], "novo_recorde": resumo["novo_recorde"],
                "posicao_ranking": posicao, "fala": fala}
        self.atualizar_status()
        self.mostrar("resultado")
        self.telas["resultado"].exibir(info)
        return info

    def tocar_vitoria(self, resultado):
        """Toca o áudio do personagem vencedor (se o som estiver ligado)."""
        self.som.ativo = bool(self.config.get("som", True))
        return self.som.tocar_vitoria(resultado)

    # ---------------------------------------------------------- saída
    def sair(self):
        try:
            self.som.parar()
            self.salvar()
        finally:
            self.root.destroy()
