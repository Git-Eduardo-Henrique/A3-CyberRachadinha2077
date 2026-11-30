"""Interface Tkinter do CyberRachadinha; toda regra permanece nos módulos de domínio."""

import time
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

from src.desafios import carregar_perguntas, corrigir_resposta
from src.loja import ITENS, comprar
from src.partida import Jogo, META_M
from src.pistas import PISTAS
from src.persistencia import (
    carregar_historico,
    carregar_perfil,
    salvar_perfil,
    salvar_resultado,
)
from src.robos import PERSONAGENS


FUNDO = "#0A1022"
PAINEL = "#141E38"
PAINEL_2 = "#1B2948"
TEXTO = "#ECF4FF"
MUTED = "#A9B6D0"
CIANO = "#36DDF5"
ROSA = "#FF4EC7"
VERDE = "#57E39B"
OURO = "#FFC857"


class GameApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CyberRachadinha | Brasil 2077")
        self.root.geometry("1180x760")
        self.root.minsize(980, 660)
        self.root.configure(bg=FUNDO)
        self.root.protocol("WM_DELETE_WINDOW", self._fechar)
        self.perfil = carregar_perfil()
        self.historico = carregar_historico()
        self.tela = "inicio"
        self.jogo = None
        self.corrida_ativa = False
        self.contagem = None
        self._ultima_atualizacao = time.perf_counter()
        self._teclas = set()
        self._resultado_salvo = False
        self._pergunta = None
        self._imagens_personagens = {}
        self._configurar_estilo()
        self._construir_layout()
        self.root.bind_all("<KeyPress>", self._tecla_pressionada)
        self.root.bind_all("<KeyRelease>", self._tecla_soltagem)
        self._mostrar_inicio()
        self.root.after(40, self._tick)

    def _configurar_estilo(self):
        estilo = ttk.Style()
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass
        estilo.configure("TFrame", background=FUNDO)
        estilo.configure("Panel.TFrame", background=PAINEL)
        estilo.configure("TLabel", background=FUNDO, foreground=TEXTO, font=("Segoe UI", 11))
        estilo.configure("Muted.TLabel", background=FUNDO, foreground=MUTED, font=("Segoe UI", 10))
        estilo.configure("Title.TLabel", background=FUNDO, foreground=TEXTO, font=("Segoe UI", 28, "bold"))
        estilo.configure("Subtitle.TLabel", background=FUNDO, foreground=CIANO, font=("Segoe UI", 12, "bold"))
        estilo.configure("Panel.TLabel", background=PAINEL, foreground=TEXTO, font=("Segoe UI", 11))
        estilo.configure("PanelTitle.TLabel", background=PAINEL, foreground=TEXTO, font=("Segoe UI", 17, "bold"))
        estilo.configure("TButton", font=("Segoe UI", 10, "bold"), padding=(13, 9), background=PAINEL_2, foreground=TEXTO)
        estilo.map("TButton", background=[("active", "#2B3D65"), ("disabled", "#252B3B")])
        estilo.configure("Accent.TButton", background=CIANO, foreground="#07121E")
        estilo.map("Accent.TButton", background=[("active", "#82F1FF")])
        estilo.configure("Pink.TButton", background=ROSA, foreground="#1C0D22")
        estilo.configure("Horizontal.TProgressbar", troughcolor=PAINEL_2, background=CIANO, bordercolor=PAINEL_2, lightcolor=CIANO, darkcolor=CIANO)

    def _construir_layout(self):
        self.shell = tk.Frame(self.root, bg=FUNDO)
        self.shell.pack(fill="both", expand=True)
        self.sidebar = tk.Frame(self.shell, bg="#0D1730", width=220, padx=18, pady=20)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar, text="CYBER\nRACHADINHA", bg="#0D1730", fg=CIANO, justify="left", font=("Segoe UI", 19, "bold")).pack(anchor="w", pady=(4, 6))
        tk.Label(self.sidebar, text="BRASIL • 2077", bg="#0D1730", fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 25))
        for texto, comando in (("⌂  Central", self._mostrar_inicio), ("◉  Escolher piloto", self._mostrar_personagens), ("▤  Pistas", self._mostrar_pistas), ("✦  Oficina", self._mostrar_loja), ("⌘  Desafio Python", self._mostrar_desafio), ("≡  Ranking", self._mostrar_ranking)):
            ttk.Button(self.sidebar, text=texto, command=comando).pack(fill="x", pady=4)
        tk.Frame(self.sidebar, bg="#263455", height=1).pack(fill="x", pady=(22, 13))
        self.creditos_sidebar = tk.Label(self.sidebar, bg="#0D1730", fg=OURO, font=("Segoe UI", 11, "bold"), anchor="w")
        self.creditos_sidebar.pack(fill="x")
        self.nav_note = tk.Label(self.sidebar, text="Uma sátira futurista\n100% fictícia", bg="#0D1730", fg=MUTED, justify="left", font=("Segoe UI", 9))
        self.nav_note.pack(side="bottom", anchor="w")
        self.main_area = tk.Frame(self.shell, bg=FUNDO, padx=28, pady=20)
        self.main_area.pack(side="left", fill="both", expand=True)
        self.header = tk.Frame(self.main_area, bg=FUNDO)
        self.header.pack(fill="x", pady=(0, 15))
        self.header_title = tk.Label(self.header, bg=FUNDO, fg=TEXTO, font=("Segoe UI", 11, "bold"))
        self.header_title.pack(side="left")
        self.header_status = tk.Label(self.header, bg=FUNDO, fg=MUTED, font=("Segoe UI", 10))
        self.header_status.pack(side="right")
        self.content = tk.Frame(self.main_area, bg=FUNDO)
        self.content.pack(fill="both", expand=True)
        self._atualizar_creditos()

    def _atualizar_creditos(self):
        self.creditos_sidebar.configure(text=f"CRÉDITOS  ◈  {self.perfil.get('creditos', 0)}")
        self.header_status.configure(text=f"{self.perfil.get('vitorias', 0)} vitórias  •  {self.perfil.get('empates', 0)} empates")

    def _limpar(self, titulo="CYBERRACHADINHA"):
        self.tela = titulo.lower().split()[0]
        for filho in self.content.winfo_children():
            filho.destroy()
        self.header_title.configure(text=titulo.upper())
        self._atualizar_creditos()

    def _titulo(self, titulo, subtitulo):
        ttk.Label(self.content, text=titulo, style="Title.TLabel").pack(anchor="w", pady=(8, 3))
        ttk.Label(self.content, text=subtitulo, style="Muted.TLabel", wraplength=850).pack(anchor="w", pady=(0, 20))

    def _cartao(self, pai, titulo, texto, cor=CIANO):
        quadro = tk.Frame(pai, bg=PAINEL, padx=18, pady=16, highlightthickness=1, highlightbackground="#27395E")
        tk.Label(quadro, text=titulo, bg=PAINEL, fg=cor, font=("Segoe UI", 14, "bold"), anchor="w").pack(fill="x")
        tk.Label(quadro, text=texto, bg=PAINEL, fg=MUTED, font=("Segoe UI", 10), justify="left", anchor="w", wraplength=400).pack(fill="x", pady=(8, 0))
        return quadro

    def _mostrar_inicio(self):
        self._limpar("Central de comando")
        self.tela = "inicio"
        self._titulo("O futuro chegou. A licitação ainda não.", "Escolha seu robô, prepare a máquina e dispute a corrida oficial do Brasil de 2077.")
        hero = tk.Frame(self.content, bg="#101E3B", padx=26, pady=24, highlightthickness=1, highlightbackground="#25547A")
        hero.pack(fill="x", pady=(0, 17))
        tk.Label(hero, text="400 METROS DE PURA BUROCRACIA", bg="#101E3B", fg=CIANO, font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(hero, text="Dois pilotos. Uma linha de chegada. Quatro comissões para apurar quem moveu o cone.", bg="#101E3B", fg=TEXTO, font=("Segoe UI", 11)).pack(anchor="w", pady=(7, 17))
        ttk.Button(hero, text="INICIAR CORRIDA  →", style="Accent.TButton", command=self._mostrar_personagens).pack(anchor="w")
        row = tk.Frame(self.content, bg=FUNDO)
        row.pack(fill="x")
        for personagem_id, p in PERSONAGENS.items():
            c = tk.Frame(row, bg=PAINEL, padx=14, pady=12, highlightthickness=1, highlightbackground=p["cor"])
            c.pack(side="left", fill="both", expand=True, padx=(0, 12))
            self._desenhar_avatar(c, personagem_id, max_lado=120)
            tk.Label(c, text=p["nome"], bg=PAINEL, fg=p["cor"], font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(4, 2))
            tk.Label(c, text=p["frase"], bg=PAINEL, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        footer = tk.Label(self.content, text="Pistas brasileiras • Eventos aleatórios • Loja de melhorias • Perguntas de Python • Ranking salvo em JSON", bg=FUNDO, fg=MUTED, font=("Segoe UI", 10))
        footer.pack(anchor="w", pady=20)
        tk.Label(self.content, text="Criadores do projeto: Eduardo Henrique | Mateus Martins | Pedro Henrique Camilo", bg=FUNDO, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 8))

    def _mostrar_personagens(self):
        self._limpar("Escolha seu piloto")
        self.tela = "personagens"
        self._titulo("Escolha quem vai para a pista", "O outro personagem será o único rival controlado pela CPU.")
        row = tk.Frame(self.content, bg=FUNDO)
        row.pack(fill="x", expand=True, pady=16)
        for personagem_id, p in PERSONAGENS.items():
            card = tk.Frame(row, bg=PAINEL, padx=24, pady=20, highlightthickness=2, highlightbackground=p["cor"])
            card.pack(side="left", fill="both", expand=True, padx=(0, 14))
            self._desenhar_avatar(card, personagem_id, max_lado=210)
            tk.Label(card, text=p["nome"], bg=PAINEL, fg=p["cor"], font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(14, 4))
            tk.Label(card, text=p["frase"], bg=PAINEL, fg=MUTED, font=("Segoe UI", 11)).pack(anchor="w", pady=(0, 18))
            ttk.Button(card, text=f"CORRER COM {p['nome'].upper()}", style="Accent.TButton", command=lambda pid=personagem_id: self._selecionar_personagem(pid)).pack(anchor="w")

    def _desenhar_avatar(self, pai, personagem_id, max_lado=210):
        imagem = self._imagens_personagens.get((personagem_id, max_lado))
        if imagem is None:
            caminho = Path(__file__).resolve().parents[1] / "assets" / "personagens" / f"{personagem_id}.ppm"
            imagem = tk.PhotoImage(file=str(caminho))
            fator = max(1, (max(imagem.width(), imagem.height()) + max_lado - 1) // max_lado)
            if fator > 1:
                imagem = imagem.subsample(fator, fator)
            self._imagens_personagens[(personagem_id, max_lado)] = imagem
        etiqueta = tk.Label(pai, image=imagem, bg=PAINEL, highlightthickness=0)
        etiqueta.image = imagem
        etiqueta.pack(anchor="center", pady=(0, 6))

    def _selecionar_personagem(self, personagem_id):
        self.perfil["personagem"] = personagem_id
        salvar_perfil(self.perfil)
        self._mostrar_pistas()

    def _mostrar_pistas(self):
        self._limpar("Seleção de pistas")
        self.tela = "pistas"
        self._titulo("Escolha o circuito", "Cada pista tem aderência própria. A física muda; a promessa de entrega continua em análise.")
        grid = tk.Frame(self.content, bg=FUNDO)
        grid.pack(fill="both", expand=True)
        for index, (pista_id, pista) in enumerate(PISTAS.items()):
            card = self._cartao(grid, pista["nome"], f"{pista['subtitulo']}\n\nCondição: {pista['clima']}\nAderência: {pista['aderencia']:.0%}", pista["destaque"])
            card.grid(row=index // 2, column=index % 2, sticky="nsew", padx=(0, 13), pady=(0, 13))
            ttk.Button(card, text="ESCOLHER ESTA PISTA", command=lambda pid=pista_id: self._iniciar_corrida(pid)).pack(anchor="w", pady=(15, 0))
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        grid.rowconfigure(0, weight=1)
        grid.rowconfigure(1, weight=1)

    def _iniciar_corrida(self, pista_id):
        self.jogo = Jogo(self.perfil.get("personagem", "luladroid"), pista_id, self.perfil.get("melhorias"))
        self._resultado_salvo = False
        self.corrida_ativa = False
        self.contagem = 3
        self._mostrar_corrida()
        self._proxima_contagem()

    def _mostrar_corrida(self):
        self._limpar("Corrida ao vivo")
        self.tela = "corrida"
        pista = self.jogo.pista
        self._titulo(pista["nome"], pista["subtitulo"])
        hud = tk.Frame(self.content, bg=PAINEL, padx=14, pady=10)
        hud.pack(fill="x", pady=(0, 10))
        self.hud_tempo = tk.Label(hud, text="TEMPO  0.00 s", bg=PAINEL, fg=OURO, font=("Segoe UI", 12, "bold"))
        self.hud_tempo.pack(side="left", padx=(0, 24))
        self.hud_velocidade = tk.Label(hud, text="VELOCIDADE  0 km/h", bg=PAINEL, fg=CIANO, font=("Segoe UI", 12, "bold"))
        self.hud_velocidade.pack(side="left", padx=(0, 24))
        self.hud_marcha = tk.Label(hud, text="MARCHA  1", bg=PAINEL, fg=VERDE, font=("Segoe UI", 12, "bold"))
        self.hud_marcha.pack(side="left")
        self.hud_nitro = tk.Label(hud, text="NITRO  1", bg=PAINEL, fg=ROSA, font=("Segoe UI", 12, "bold"))
        self.hud_nitro.pack(side="right")
        self.canvas = tk.Canvas(self.content, height=340, bg=self._canvas_bg(pista["fundo"]), highlightthickness=1, highlightbackground="#33496F")
        self.canvas.pack(fill="x", expand=True)
        self.race_info = tk.Frame(self.content, bg=FUNDO, height=65)
        self.race_info.pack(fill="x", pady=(9, 0))
        self.race_hint = tk.Label(self.race_info, text="Segure ESPAÇO para acelerar  •  SHIFT troca marcha  •  N nitro  •  P pausa  •  ESC menu", bg=FUNDO, fg=MUTED, font=("Segoe UI", 9))
        self.race_hint.pack(side="left", anchor="w")
        self.event_actions = tk.Frame(self.race_info, bg=FUNDO)
        self._desenhar_corrida()

    @staticmethod
    def _canvas_bg(hex_color):
        return hex_color

    def _proxima_contagem(self):
        if self.tela != "corrida":
            return
        self.canvas.delete("countdown")
        if self.contagem > 0:
            largura = max(1, self.canvas.winfo_width())
            altura = max(1, self.canvas.winfo_height())
            self.countdown_id = self.canvas.create_text(largura / 2, altura / 2, text=str(self.contagem), fill=OURO, font=("Segoe UI", 48, "bold"), tags="countdown")
            self.contagem -= 1
            self.root.after(850, self._proxima_contagem)
        else:
            largura = max(1, self.canvas.winfo_width())
            altura = max(1, self.canvas.winfo_height())
            self.canvas.create_text(largura / 2, altura / 2, text="VAI!", fill=VERDE, font=("Segoe UI", 38, "bold"), tags="countdown")
            self.corrida_ativa = True
            self._ultima_atualizacao = time.perf_counter()
            self.root.after(450, lambda: self.canvas.delete("countdown"))

    def _tick(self):
        agora = time.perf_counter()
        dt = min(0.1, max(0.001, agora - self._ultima_atualizacao))
        self._ultima_atualizacao = agora
        if self.tela == "corrida" and self.corrida_ativa and self.jogo and not self.jogo.finalizada:
            evento = self.jogo.atualizar(dt, acelerando=("space" in self._teclas))
            if evento:
                self._mostrar_escolha_evento(evento)
            self._desenhar_corrida()
            self._atualizar_hud()
            if self.jogo.finalizada:
                self.corrida_ativa = False
                self._encerrar_corrida()
        self.root.after(40, self._tick)

    def _atualizar_hud(self):
        j = self.jogo
        self.hud_tempo.configure(text=f"TEMPO  {j.tempo:05.2f} s")
        self.hud_velocidade.configure(text=f"VELOCIDADE  {j.jogador.kmh:03.0f} km/h")
        self.hud_marcha.configure(text=f"MARCHA  {j.jogador.marcha}")
        self.hud_nitro.configure(text=f"NITRO  {j.jogador.nitro_restante}")
        if j.evento_pendente:
            self.race_hint.configure(text="Evento na pista: escolha como responder.", fg=OURO)
        elif j.pausada:
            self.race_hint.configure(text="CORRIDA PAUSADA  •  pressione P para retomar", fg=OURO)
        else:
            self.race_hint.configure(text="Segure ESPAÇO para acelerar  •  SHIFT troca marcha  •  N nitro  •  P pausa  •  ESC menu", fg=MUTED)

    def _desenhar_corrida(self):
        if not hasattr(self, "canvas") or not self.canvas.winfo_exists() or not self.jogo:
            return
        c = self.canvas
        c.delete("all")
        largura = max(c.winfo_width(), 760)
        altura = max(c.winfo_height(), 320)
        pista = self.jogo.pista
        # Cidade de silhuetas e letreiros do Brasil de 2077.
        c.create_rectangle(0, 0, largura, altura, fill=pista["fundo"], outline="")
        for i in range(11):
            x = i * largura / 10
            h = 65 + ((i * 37) % 100)
            c.create_rectangle(x, 185 - h, x + largura / 14, 185, fill="#172447", outline="")
            for wy in range(int(195 - h), 175, 23):
                c.create_rectangle(x + 8, wy, x + 14, wy + 7, fill="#48C8E8" if i % 2 else "#FFB35E", outline="")
        c.create_text(22, 25, text="BRASIL 2077  /  AUTÓDROMO DA REPÚBLICA", fill=pista["destaque"], anchor="w", font=("Segoe UI", 10, "bold"))
        road_top = 190
        road_bottom = altura - 26
        c.create_rectangle(0, road_top, largura, road_bottom, fill="#292E3A", outline="")
        c.create_line(0, (road_top + road_bottom) / 2, largura, (road_top + road_bottom) / 2, fill="#9AA4B7", dash=(14, 12), width=2)
        c.create_line(0, road_top + 3, largura, road_top + 3, fill=pista["destaque"], width=3)
        c.create_line(0, road_bottom - 3, largura, road_bottom - 3, fill=pista["destaque"], width=3)
        left, right = 72, largura - 70
        finish_x = right
        for i in range(10):
            xx = finish_x - 18 + i * 4
            c.create_rectangle(xx, road_top + 6, xx + 4, road_bottom - 6, fill="#F1F3F8" if i % 2 else "#1A1E28", outline="")
        c.create_text(finish_x, road_top - 11, text="META 400 m", fill=OURO, font=("Segoe UI", 9, "bold"))
        c.create_text(22, road_top + 32, text="PILOTO", fill=MUTED, anchor="w", font=("Segoe UI", 8, "bold"))
        c.create_text(22, road_top + 104, text="CPU", fill=MUTED, anchor="w", font=("Segoe UI", 8, "bold"))
        for marca in (100, 200, 300):
            mx = left + (right - left) * marca / META_M
            c.create_line(mx, road_top + 7, mx, road_bottom - 7, fill="#69758D", dash=(3, 7))
            c.create_text(mx, road_top + 12, text=str(marca), fill="#D8DEEB", font=("Segoe UI", 8))
        for v, y in ((self.jogo.jogador, road_top + 58), (self.jogo.cpu, road_top + 130)):
            x = left + (right - left) * min(1.0, v.distancia_m / META_M)
            self._desenhar_carro(c, x, y, v.cor, v.definicao["neon"], v.definicao["simbolo"])
            c.create_text(left, y + 24, text=f"{v.distancia_m:05.1f} m", fill=TEXTO, anchor="w", font=("Segoe UI", 8, "bold"))
        if self.jogo.pausada:
            c.create_rectangle(largura / 2 - 105, 68, largura / 2 + 105, 116, fill="#0A1022", outline=OURO, width=2)
            c.create_text(largura / 2, 92, text="PAUSADO", fill=OURO, font=("Segoe UI", 22, "bold"))

    @staticmethod
    def _desenhar_carro(canvas, x, y, cor, neon, simbolo):
        canvas.create_oval(x - 38, y - 5, x + 39, y + 16, fill="#07101C", outline="")
        canvas.create_polygon(x - 32, y - 12, x - 19, y - 25, x + 13, y - 25, x + 28, y - 12, x + 39, y - 8, x + 37, y + 6, x - 34, y + 6, fill=cor, outline=neon, width=2)
        canvas.create_polygon(x - 15, y - 22, x - 8, y - 31, x + 8, y - 31, x + 20, y - 13, fill="#9CEBFA", outline="")
        canvas.create_oval(x - 24, y, x - 11, y + 13, fill="#111827", outline=neon, width=2)
        canvas.create_oval(x + 18, y, x + 31, y + 13, fill="#111827", outline=neon, width=2)
        canvas.create_text(x + 2, y - 13, text=("L-13" if simbolo == "L" else "B-22"), fill="#0B1724", font=("Segoe UI", 7, "bold"))

    def _mostrar_escolha_evento(self, evento):
        for filho in self.event_actions.winfo_children():
            filho.destroy()
        self.event_actions.pack(side="right", anchor="e")
        self.event_actions.configure(bg=FUNDO)
        tk.Label(self.event_actions, text=f"{evento['titulo']}  •  {evento['descricao']}", bg=FUNDO, fg=OURO, font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        ttk.Button(self.event_actions, text="Desviar", command=lambda: self._resolver_evento("desviar")).pack(side="left", padx=3)
        ttk.Button(self.event_actions, text="Atravessar", command=lambda: self._resolver_evento("atravessar")).pack(side="left", padx=3)
        if self.jogo.jogador.escudos > 0:
            ttk.Button(self.event_actions, text=f"Escudo ({self.jogo.jogador.escudos})", command=lambda: self._resolver_evento("escudo")).pack(side="left", padx=3)

    def _resolver_evento(self, escolha):
        try:
            mensagem = self.jogo.resolver_evento(escolha)
        except (ValueError, RuntimeError) as erro:
            messagebox.showerror("Evento da pista", str(erro), parent=self.root)
            return
        for filho in self.event_actions.winfo_children():
            filho.destroy()
        self.event_actions.pack_forget()
        self.race_hint.configure(text=mensagem, fg=VERDE)

    def _tecla_pressionada(self, evento):
        tecla = evento.keysym.lower()
        if tecla in self._teclas:
            return
        self._teclas.add(tecla)
        if self.tela != "corrida" or not self.jogo:
            return
        if tecla in ("p", "escape") and (self.corrida_ativa or self.jogo.pausada):
            self.jogo.alternar_pausa()
            self.corrida_ativa = not self.jogo.pausada
            self._desenhar_corrida()
        elif not self.corrida_ativa:
            return
        elif tecla in ("shift_l", "shift_r"):
            self.jogo.trocar_marcha()
        elif tecla == "n":
            if not self.jogo.ativar_nitro():
                self.race_hint.configure(text="Sem carga de nitro. A oficina aceita créditos.", fg=ROSA)
        elif tecla == "r":
            if messagebox.askyesno("Reiniciar corrida?", "A corrida atual será descartada. Reiniciar?", parent=self.root):
                self._iniciar_corrida(self.jogo.pista_id)

    def _tecla_soltagem(self, evento):
        self._teclas.discard(evento.keysym.lower())

    def _encerrar_corrida(self):
        if self._resultado_salvo:
            return
        self._resultado_salvo = True
        recompensa = {"vitoria": 25, "empate": 15, "derrota": 8}[self.jogo.resultado]
        self.perfil["creditos"] = int(self.perfil.get("creditos", 0)) + recompensa
        registro = {
            "resultado": self.jogo.resultado,
            "personagem": self.jogo.jogador.nome,
            "rival": self.jogo.cpu.nome,
            "pista": self.jogo.pista["nome"],
            "tempo_jogador": round(self.jogo.jogador.tempo_chegada, 3),
            "tempo_cpu": round(self.jogo.cpu.tempo_chegada, 3),
            "pontuacao": self.jogo.pontuacao,
            "creditos": recompensa,
            "eventos": [e["titulo"] for e in self.jogo.eventos_ocorridos],
            "data": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        salvar_resultado(self.perfil, registro)
        self.historico = carregar_historico()
        self._atualizar_creditos()
        self._mostrar_resultado(registro)

    def _mostrar_resultado(self, registro):
        self._limpar("Resultado da corrida")
        self.tela = "resultado"
        titulos = {"vitoria": "VITÓRIA! A promessa chegou antes.", "derrota": "DERROTA! O recurso foi protocolado.", "empate": "EMPATE! O caso vai para o fotofinish."}
        cor = VERDE if registro["resultado"] == "vitoria" else (OURO if registro["resultado"] == "empate" else ROSA)
        tk.Label(self.content, text=titulos[registro["resultado"]], bg=FUNDO, fg=cor, font=("Segoe UI", 27, "bold")).pack(anchor="w", pady=(28, 8))
        tk.Label(self.content, text=f"{registro['personagem']} × {registro['rival']}   •   {registro['pista']}", bg=FUNDO, fg=TEXTO, font=("Segoe UI", 14)).pack(anchor="w", pady=6)
        stats = tk.Frame(self.content, bg=FUNDO)
        stats.pack(fill="x", pady=22)
        for nome, valor, tone in (("SEU TEMPO", f"{registro['tempo_jogador']:.2f} s", CIANO), ("CPU", f"{registro['tempo_cpu']:.2f} s", ROSA), ("PONTOS", str(registro["pontuacao"]), OURO), ("RECOMPENSA", f"+{registro['creditos']} ◈", VERDE)):
            c = self._cartao(stats, nome, valor, tone)
            c.pack(side="left", fill="both", expand=True, padx=(0, 10))
        buttons = tk.Frame(self.content, bg=FUNDO)
        buttons.pack(anchor="w", pady=12)
        ttk.Button(buttons, text="CORRER DE NOVO", style="Accent.TButton", command=self._mostrar_pistas).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="DESAFIO PYTHON", command=self._mostrar_desafio).pack(side="left", padx=8)
        ttk.Button(buttons, text="VER RANKING", command=self._mostrar_ranking).pack(side="left", padx=8)

    def _mostrar_loja(self):
        self._limpar("Oficina de melhorias")
        self.tela = "loja"
        self._titulo("Loja de performance", "Ganhe créditos em corrida e desafios. Os níveis comprados ficam no perfil JSON.")
        grid = tk.Frame(self.content, bg=FUNDO)
        grid.pack(fill="both", expand=True)
        melhorias = self.perfil.setdefault("melhorias", {})
        descricoes = {
            "turbo": "Aumenta a velocidade máxima. Promessa de potência com entrega imediata.",
            "nitro": "Adiciona uma carga de nitro por corrida.",
            "escudo": "Permite neutralizar um evento ruim na pista.",
            "motor": "Aumenta a aceleração do veículo.",
        }
        for index, item_id in enumerate(ITENS):
            item = ITENS[item_id]
            nivel = melhorias.get(item["campo"], 0)
            card = self._cartao(grid, item["nome"], f"{descricoes[item_id]}\n\nNível: {nivel}/{item['maximo']}  •  Custo: {item['preco']} créditos", (CIANO, ROSA, VERDE, OURO)[index])
            card.grid(row=index // 2, column=index % 2, sticky="nsew", padx=(0, 13), pady=(0, 13))
            ttk.Button(card, text="ADQUIRIR", command=lambda iid=item_id: self._comprar_item(iid)).pack(anchor="w", pady=(12, 0))
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        grid.rowconfigure(0, weight=1)
        grid.rowconfigure(1, weight=1)

    def _comprar_item(self, item_id):
        ok, mensagem = comprar(self.perfil, item_id)
        if ok:
            salvar_perfil(self.perfil)
            self._mostrar_loja()
        messagebox.showinfo("Oficina", mensagem, parent=self.root)

    def _mostrar_desafio(self):
        self._limpar("Desafio Python")
        self.tela = "desafio"
        self._titulo("Responda e financie o turbo", "Cada pergunta correta rende 10 créditos. Cada questão só recompensa uma vez por perfil.")
        try:
            perguntas = carregar_perguntas()
        except (OSError, ValueError) as erro:
            ttk.Label(self.content, text=f"Banco de perguntas indisponível: {erro}").pack(anchor="w")
            return
        concluidas = set(self.perfil.get("perguntas_concluidas", []))
        disponiveis = [p for p in perguntas if p["id"] not in concluidas]
        if not disponiveis:
            ttk.Label(self.content, text="Você concluiu todas as perguntas desta temporada! Novas questões chegam no próximo pacote de atualização.", wraplength=800).pack(anchor="w", pady=18)
            return
        import random
        self._pergunta = random.choice(disponiveis)
        card = tk.Frame(self.content, bg=PAINEL, padx=22, pady=20)
        card.pack(fill="x", pady=10)
        tk.Label(card, text=f"QUESTÃO {self._pergunta['id']}  •  {self._pergunta['categoria'].upper()}", bg=PAINEL, fg=CIANO, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(card, text=self._pergunta["pergunta"], bg=PAINEL, fg=TEXTO, justify="left", font=("Segoe UI", 15, "bold"), wraplength=800).pack(anchor="w", pady=(12, 16))
        self.quiz_buttons = []
        for index, alternativa in enumerate(self._pergunta["alternativas"]):
            button = ttk.Button(card, text=alternativa, command=lambda i=index: self._responder_desafio(i))
            button.pack(fill="x", pady=4)
            self.quiz_buttons.append(button)
        self.quiz_feedback = tk.Label(card, text="", bg=PAINEL, fg=VERDE, justify="left", font=("Segoe UI", 11), wraplength=800)
        self.quiz_feedback.pack(anchor="w", pady=(12, 0))

    def _responder_desafio(self, indice):
        if not self._pergunta:
            return
        correta, premio, explicacao = corrigir_resposta(self._pergunta, indice)
        for button in self.quiz_buttons:
            button.configure(state="disabled")
        if correta:
            self.perfil["creditos"] = int(self.perfil.get("creditos", 0)) + premio
            concluidas = self.perfil.setdefault("perguntas_concluidas", [])
            concluidas.append(self._pergunta["id"])
            tom = VERDE
            titulo = f"Correto! +{premio} créditos."
        else:
            tom = ROSA
            titulo = "Resposta incorreta. Sem desconto de créditos."
        salvar_perfil(self.perfil)
        self._atualizar_creditos()
        self.quiz_feedback.configure(text=f"{titulo}\n{explicacao}", fg=tom)

    def _mostrar_ranking(self):
        self._limpar("Ranking da República")
        self.tela = "ranking"
        self._titulo("Hall da fama e dos carimbos", "Resultados locais organizados por pontuação. O ranking é salvo em JSON.")
        if not self.historico:
            ttk.Label(self.content, text="Ainda não há corridas registradas. Faça sua estreia para inaugurar o ranking.").pack(anchor="w", pady=12)
            return
        tabela = tk.Frame(self.content, bg=PAINEL, padx=14, pady=12)
        tabela.pack(fill="x", pady=10)
        cabecalhos = ("#", "PILOTO", "PISTA", "RESULTADO", "TEMPO", "PONTOS")
        for col, texto in enumerate(cabecalhos):
            tk.Label(tabela, text=texto, bg=PAINEL, fg=CIANO, font=("Segoe UI", 9, "bold"), anchor="w").grid(row=0, column=col, sticky="ew", padx=5, pady=(0, 7))
        ordenado = sorted(self.historico, key=lambda r: (-int(r.get("pontuacao", 0)), float(r.get("tempo_jogador", 9999))))[:15]
        for linha, registro in enumerate(ordenado, 1):
            vals = (str(linha), registro.get("personagem", "—"), registro.get("pista", "—"), registro.get("resultado", "—").upper(), f"{registro.get('tempo_jogador', 0):.2f} s", str(registro.get("pontuacao", 0)))
            for col, valor in enumerate(vals):
                tk.Label(tabela, text=valor, bg=PAINEL, fg=TEXTO if linha % 2 else MUTED, font=("Segoe UI", 10), anchor="w").grid(row=linha, column=col, sticky="ew", padx=5, pady=5)
        for col, weight in enumerate((1, 2, 3, 2, 2, 1)):
            tabela.columnconfigure(col, weight=weight)

    def _fechar(self):
        if self.perfil:
            salvar_perfil(self.perfil)
        self.root.destroy()
