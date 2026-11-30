"""Classe-base das telas. Cada tela é um Frame dentro da área principal."""
from tkinter import ttk


class Tela:
    nome = ""

    def __init__(self, app, pai):
        self.app = app
        self.root = app.root
        self.fontes = app.fontes
        self.frame = ttk.Frame(pai)
        self.construir()

    # ---- ciclo de vida -----------------------------------------------------
    def construir(self):  # pragma: no cover - sobrescrito
        pass

    def ao_mostrar(self):
        """Chamado toda vez que a tela aparece (atualize os dados aqui)."""

    def ao_esconder(self):
        """Chamado quando a tela deixa de ser exibida (pare animações aqui)."""

    def tecla_press(self, keysym):
        """Recebe teclas pressionadas (somente a tela ativa)."""

    def tecla_release(self, keysym):
        """Recebe teclas soltas (somente a tela ativa)."""

    # ---- utilidades ---------------------------------------------------------
    def cabecalho(self, titulo, subtitulo=""):
        topo = ttk.Frame(self.frame)
        topo.pack(fill="x", padx=22, pady=(18, 8))
        ttk.Label(topo, text=titulo, style="Titulo.TLabel").pack(anchor="w")
        if subtitulo:
            ttk.Label(topo, text=subtitulo, style="Suave.TLabel").pack(anchor="w")
        return topo
