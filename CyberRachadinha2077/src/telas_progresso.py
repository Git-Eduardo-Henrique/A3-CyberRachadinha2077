"""Telas de progresso: Loja, Sabatina Python, Ranking/Estatísticas e Configurações."""
import tkinter as tk
from tkinter import messagebox, ttk

from . import configuracoes as cfg
from . import desafios, loja, pistas, pontuacao, personagens
from .perfil import MAX_CONSUMIVEL, MAX_NIVEL, Perfil
from .tela_base import Tela


# ----------------------------------------------------------------------- Loja
class TelaLoja(Tela):
    nome = "loja"

    def construir(self):
        self.cabecalho("Loja de Melhorias",
                       "Nitro, turbo, escudos e upgrades. Pague em créditos (corridas, PIX e Sabatina).")
        self.var_saldo = tk.StringVar()
        self.var_msg = tk.StringVar()
        ttk.Label(self.frame, textvariable=self.var_saldo, style="Sub.TLabel").pack(anchor="w", padx=24)
        ttk.Label(self.frame, text="CONSUMÍVEIS (levados para a próxima corrida)",
                  style="Titulo.TLabel", font=self.fontes["subtitulo"]).pack(anchor="w", padx=24, pady=(12, 4))

        grade = ttk.Frame(self.frame)
        grade.pack(fill="x", padx=18)
        self.estoque = {}
        for i, (item_id, item) in enumerate(loja.CONSUMIVEIS.items()):
            grade.columnconfigure(i, weight=1)
            carta = ttk.Frame(grade, style="Painel.TFrame", padding=12)
            carta.grid(row=0, column=i, padx=6, pady=4, sticky="nsew")
            ttk.Label(carta, text=item["nome"], style="PainelTitulo.TLabel",
                      font=self.fontes["subtitulo"]).pack(anchor="w")
            ttk.Label(carta, text=item["descricao"], style="Painel.TLabel", wraplength=250,
                      justify="left").pack(anchor="w", pady=4)
            var = tk.StringVar()
            self.estoque[item_id] = var
            ttk.Label(carta, textvariable=var, style="PainelSuave.TLabel").pack(anchor="w")
            ttk.Button(carta, text=f"Comprar ({item['preco']} créditos)", style="Ciano.TButton",
                       command=lambda k=item_id: self._comprar_consumivel(k)).pack(fill="x", pady=(8, 0))

        ttk.Label(self.frame, text="MELHORIAS PERMANENTES", style="Titulo.TLabel",
                  font=self.fontes["subtitulo"]).pack(anchor="w", padx=24, pady=(16, 4))
        self.linhas_melhoria = {}
        for melhoria_id, info in loja.MELHORIAS.items():
            linha = ttk.Frame(self.frame, style="Painel.TFrame", padding=10)
            linha.pack(fill="x", padx=24, pady=3)
            ttk.Label(linha, text=info["nome"], style="Painel.TLabel", width=26,
                      font=self.fontes["negrito"]).pack(side="left")
            ttk.Label(linha, text=info["descricao"], style="PainelSuave.TLabel",
                      wraplength=380).pack(side="left", padx=8)
            botao = ttk.Button(linha, text="Comprar", style="Ciano.TButton",
                               command=lambda k=melhoria_id: self._comprar_melhoria(k))
            botao.pack(side="right")
            barra = ttk.Progressbar(linha, maximum=MAX_NIVEL, value=0, length=90,
                                    style="Amarelo.Horizontal.TProgressbar")
            barra.pack(side="right", padx=10)
            self.linhas_melhoria[melhoria_id] = {"botao": botao, "barra": barra}
        ttk.Label(self.frame, textvariable=self.var_msg, style="Ok.TLabel").pack(anchor="w", padx=24, pady=10)

    def ao_mostrar(self):
        self.var_msg.set("")
        self._atualizar()

    def _atualizar(self):
        p = self.app.perfil
        self.var_saldo.set(f"Saldo: {p.creditos} créditos")
        for item_id, var in self.estoque.items():
            var.set(f"Em estoque: {p.inventario[item_id]} / {MAX_CONSUMIVEL}")
        for melhoria_id, widgets in self.linhas_melhoria.items():
            nivel = p.melhorias[melhoria_id]
            widgets["barra"].configure(value=nivel)
            preco = loja.preco_proximo_nivel(melhoria_id, nivel)
            if preco is None:
                widgets["botao"].configure(text="Nível máximo", state="disabled")
            else:
                widgets["botao"].configure(text=f"Nível {nivel + 1} ({preco} cr.)", state="normal")
        self.app.atualizar_status()

    def _resultado(self, ok, msg):
        self.var_msg.set(msg)
        if ok:
            self.app.salvar()
        self._atualizar()

    def _comprar_consumivel(self, item_id):
        self._resultado(*loja.comprar_consumivel(self.app.perfil, item_id))

    def _comprar_melhoria(self, melhoria_id):
        self._resultado(*loja.comprar_melhoria(self.app.perfil, melhoria_id))


# ------------------------------------------------------------------ Sabatina
class TelaSabatina(Tela):
    nome = "sabatina"

    def construir(self):
        self.cabecalho("Sabatina Python",
                       "Responda perguntas de programação e ganhe créditos. Sem pegadinha de CPI.")
        topo = ttk.Frame(self.frame)
        topo.pack(fill="x", padx=22, pady=(0, 6))
        self.var_progresso = tk.StringVar()
        ttk.Label(topo, textvariable=self.var_progresso, style="Sub.TLabel").pack(side="left")
        self.var_nivel = tk.StringVar(value="Todos")
        combo = ttk.Combobox(topo, textvariable=self.var_nivel, state="readonly", width=14,
                             values=["Todos"] + list(desafios.NIVEIS))
        combo.pack(side="right")
        ttk.Label(topo, text="Nível:").pack(side="right", padx=6)

        self.painel = ttk.Frame(self.frame, style="Painel.TFrame", padding=16)
        self.painel.pack(fill="both", expand=True, padx=22, pady=4)
        self.var_modo = tk.StringVar()
        self.var_contexto = tk.StringVar()
        self.var_pergunta = tk.StringVar()
        self.var_codigo = tk.StringVar()
        self.var_feedback = tk.StringVar()
        self.var_explica = tk.StringVar()
        ttk.Label(self.painel, textvariable=self.var_modo, style="PainelTitulo.TLabel",
                  font=self.fontes["subtitulo"]).pack(anchor="w")
        ttk.Label(self.painel, textvariable=self.var_contexto, style="PainelSuave.TLabel",
                  wraplength=820).pack(anchor="w", pady=(2, 8))
        ttk.Label(self.painel, textvariable=self.var_pergunta, style="Painel.TLabel",
                  wraplength=820, font=self.fontes["negrito"]).pack(anchor="w", pady=(0, 8))
        self.area_codigo = ttk.Frame(self.painel, style="Painel.TFrame")
        self.area_codigo.pack(fill="x")
        self.lbl_codigo = ttk.Label(self.area_codigo, textvariable=self.var_codigo,
                                    style="Codigo.TLabel", justify="left")
        self.botoes = []
        caixa = ttk.Frame(self.painel, style="Painel.TFrame")
        caixa.pack(fill="x", pady=10)
        for i in range(4):
            b = ttk.Button(caixa, text="", style="Alt.TButton",
                           command=lambda k=i: self._responder(k))
            b.pack(fill="x", pady=3)
            self.botoes.append(b)
        self.lbl_feedback = ttk.Label(self.painel, textvariable=self.var_feedback, style="Ok.TLabel",
                                      font=self.fontes["subtitulo"])
        self.lbl_feedback.pack(anchor="w")
        ttk.Label(self.painel, textvariable=self.var_explica, style="Painel.TLabel", wraplength=820,
                  justify="left").pack(anchor="w", pady=(4, 8))
        self.btn_proxima = ttk.Button(self.painel, text="Nova pergunta", style="Acao.TButton",
                                      command=self.nova_pergunta)
        self.btn_proxima.pack(anchor="w")
        self.apresentacao = None
        self.pratica = False
        self.respondida = True

    def ao_mostrar(self):
        self._atualizar_progresso()
        if self.apresentacao is None:
            self.nova_pergunta()

    def _atualizar_progresso(self):
        feitas, total = desafios.progresso(self.app.banco, self.app.perfil.desafios_concluidos)
        self.var_progresso.set(f"Concluídas: {feitas} / {total}")

    def nova_pergunta(self):
        nivel = self.var_nivel.get()
        nivel = None if nivel in ("", "Todos") else nivel
        q, pratica = desafios.sortear_questao(self.app.banco, self.app.perfil.desafios_concluidos,
                                              self.app.rng, nivel)
        if q is None:
            self.var_modo.set("Nenhuma pergunta disponível")
            self.var_pergunta.set("Verifique o arquivo dados/desafios.json.")
            return
        self.apresentacao = desafios.preparar(q, self.app.rng)
        self.pratica = pratica
        self.respondida = False
        self.var_modo.set(
            ("MODO PRÁTICA (sem créditos) • " if pratica else f"VALE {q['creditos']} CRÉDITOS • ")
            + f"{q['nivel']} • {q['tema']}")
        self.var_contexto.set(q.get("contexto", ""))
        self.var_pergunta.set(q["pergunta"])
        if q.get("codigo"):
            self.var_codigo.set(q["codigo"])
            self.lbl_codigo.pack(fill="x", pady=(0, 6))
        else:
            self.lbl_codigo.pack_forget()
        for i, b in enumerate(self.botoes):
            b.configure(text=f"{'ABCD'[i]})  {self.apresentacao.alternativas[i]}", state="normal")
        self.var_feedback.set("")
        self.var_explica.set("")
        self.btn_proxima.configure(text="Pular pergunta")

    def _responder(self, indice):
        if self.respondida or self.apresentacao is None:
            return
        self.respondida = True
        r = desafios.responder(self.app.perfil, self.apresentacao, indice, self.pratica)
        for i, b in enumerate(self.botoes):
            marca = "  ✔" if i == self.apresentacao.correta else ""
            b.configure(text=f"{'ABCD'[i]})  {self.apresentacao.alternativas[i]}{marca}", state="disabled")
        if r["acertou"]:
            extra = f" +{r['creditos']} créditos!" if r["recompensado"] else (
                " (sem créditos: prática ou já recompensada)")
            self.var_feedback.set("Correto!" + extra)
            self.lbl_feedback.configure(style="Ok.TLabel")
        else:
            self.var_feedback.set(f"Errou. Resposta certa: {r['correta_texto']}")
            self.lbl_feedback.configure(style="Erro.TLabel")
        self.var_explica.set(r["explicacao"])
        self.btn_proxima.configure(text="Próxima pergunta")
        if not self.pratica:
            self.app.salvar()
        self.app.atualizar_status()
        self._atualizar_progresso()


# -------------------------------------------------------------------- Ranking
class TelaRanking(Tela):
    nome = "ranking"
    COLUNAS = (("pos", "#", 40), ("piloto", "Piloto", 130), ("personagem", "Robô", 100),
               ("pista", "Pista", 190), ("resultado", "Resultado", 90), ("tempo", "Tempo", 80),
               ("pontos", "Pontos", 80), ("data", "Data", 130))

    def construir(self):
        self.cabecalho("Ranking e Estatísticas", "Os melhores resultados ficam salvos em dados/ranking.json.")
        filtro = ttk.Frame(self.frame)
        filtro.pack(fill="x", padx=22, pady=(0, 6))
        ttk.Label(filtro, text="Pista:").pack(side="left")
        self.var_filtro = tk.StringVar(value="Todas")
        self.combo = ttk.Combobox(filtro, textvariable=self.var_filtro, state="readonly", width=30,
                                  values=["Todas"] + [p["nome"] for p in pistas.lista_pistas()])
        self.combo.pack(side="left", padx=8)
        self.combo.bind("<<ComboboxSelected>>", lambda e: self._preencher())
        quadro = ttk.Frame(self.frame)
        quadro.pack(fill="both", expand=True, padx=22)
        self.arvore = ttk.Treeview(quadro, columns=[c[0] for c in self.COLUNAS], show="headings", height=11)
        for chave, titulo, largura in self.COLUNAS:
            self.arvore.heading(chave, text=titulo)
            self.arvore.column(chave, width=largura, anchor="center")
        barra = ttk.Scrollbar(quadro, orient="vertical", command=self.arvore.yview)
        self.arvore.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.arvore.pack(side="left", fill="both", expand=True)
        self.var_stats = tk.StringVar()
        ttk.Label(self.frame, textvariable=self.var_stats, style="Painel.TLabel", justify="left",
                  font=self.fontes["mono"]).pack(fill="x", padx=22, pady=10)

    def ao_mostrar(self):
        self._preencher()
        self._estatisticas()

    def _preencher(self):
        escolhida = self.var_filtro.get()
        pista_id = next((p["id"] for p in pistas.lista_pistas() if p["nome"] == escolhida), None)
        self.arvore.delete(*self.arvore.get_children())
        for i, e in enumerate(pontuacao.filtrar_ranking(self.app.ranking, pista_id), start=1):
            pista = pistas.PISTAS.get(e.get("pista"), {}).get("nome", "?")
            pers = personagens.PERSONAGENS.get(e.get("personagem"), {}).get("nome", "?")
            tempo = f"{e['tempo']:.2f} s" if e.get("tempo") is not None else "--"
            self.arvore.insert("", "end", values=(
                i, e.get("nome", "?"), pers, pista,
                {"vitoria": "Vitória", "derrota": "Derrota", "empate": "Empate"}.get(e.get("resultado"), "?"),
                tempo, e.get("pontos", 0), e.get("data", "")))

    def _estatisticas(self):
        est = self.app.perfil.estatisticas
        linhas = [
            f"Corridas {est['corridas']}  Vitórias {est['vitorias']}  Derrotas {est['derrotas']}  "
            f"Empates {est['empates']}  Pontos {est['pontos_totais']}",
            f"Sabatina: {est['acertos']} acertos / {est['erros']} erros  •  Desvios {est['obstaculos_desviados']}"
            f"  Colisões {est['colisoes']}  Itens {est['pickups']}",
            "Recordes: " + "  ".join(
                f"{p['local'].split(',')[0]} " + (f"{self.app.perfil.melhores_tempos[p['id']]:.2f}s"
                                                   if p["id"] in self.app.perfil.melhores_tempos else "--")
                for p in pistas.lista_pistas()),
        ]
        self.var_stats.set("\n".join(linhas))


# --------------------------------------------------------------- Configurações
class TelaConfig(Tela):
    nome = "config"

    def construir(self):
        self.cabecalho("Configurações", "As mudanças são salvas automaticamente em dados/configuracoes.json.")
        corpo = ttk.Frame(self.frame)
        corpo.pack(fill="both", expand=True, padx=22)
        ttk.Label(corpo, text="Dificuldade da CPU", style="Sub.TLabel").pack(anchor="w", pady=(6, 2))
        self.var_dif = tk.StringVar()
        for chave, d in cfg.DIFICULDADES.items():
            ttk.Radiobutton(corpo, text=d["nome"], value=chave, variable=self.var_dif,
                            command=self._salvar).pack(anchor="w")
        ttk.Label(corpo, text="Jogabilidade e visual", style="Sub.TLabel").pack(anchor="w", pady=(14, 2))
        self.var_auto = tk.BooleanVar()
        self.var_fx = tk.BooleanVar()
        self.var_som = tk.BooleanVar()
        ttk.Checkbutton(corpo, text="Aceleração automática (você só troca de faixa, usa nitro e turbo)",
                        variable=self.var_auto, command=self._salvar).pack(anchor="w")
        ttk.Checkbutton(corpo, text="Efeitos visuais (linhas de velocidade, apagão, fake news)",
                        variable=self.var_fx, command=self._salvar).pack(anchor="w")
        linha_som = ttk.Frame(corpo)
        linha_som.pack(anchor="w")
        ttk.Checkbutton(linha_som, text="Som de vitória (toca o áudio de quem ganhar a corrida)",
                        variable=self.var_som, command=self._salvar).pack(side="left")
        ttk.Button(linha_som, text="Testar som", command=self._testar_som).pack(side="left", padx=10)
        ttk.Label(corpo, text="Controles", style="Sub.TLabel").pack(anchor="w", pady=(14, 2))
        ttk.Label(corpo, style="Suave.TLabel", justify="left", text=(
            "Acelerar: ESPAÇO, ↑ ou W      Freio: ↓ ou S\n"
            "Trocar de faixa: ← → ou A D   Nitro: N   Turbo: T\n"
            "Pausar: P ou ESC              Reiniciar: R")).pack(anchor="w")
        ttk.Label(corpo, text="Dados", style="Sub.TLabel").pack(anchor="w", pady=(14, 2))
        botoes = ttk.Frame(corpo)
        botoes.pack(anchor="w")
        ttk.Button(botoes, text="Zerar progresso", command=self._zerar_progresso).pack(side="left")
        ttk.Button(botoes, text="Limpar ranking", command=self._limpar_ranking).pack(side="left", padx=8)
        self.var_msg = tk.StringVar()
        ttk.Label(corpo, textvariable=self.var_msg, style="Ok.TLabel").pack(anchor="w", pady=6)
        ttk.Label(corpo, style="Suave.TLabel", wraplength=900, justify="left", text=(
            f"{cfg.TITULO} v{cfg.VERSAO}. Obra de ficção e sátira: Luladroid e BolsoTron são "
            "personagens-paródia, e as falas e situações são piadas criadas para o jogo. "
            "As piadas miram os dois lados com a mesma pontaria.")
                  ).pack(anchor="w", pady=(8, 0))

        ttk.Separator(corpo, orient="horizontal").pack(fill="x", pady=(12, 8))
        ttk.Label(corpo, text="Equipe de desenvolvimento", style="Sub.TLabel").pack(
            anchor="w", pady=(0, 3))
        ttk.Label(corpo, style="Suave.TLabel", justify="left", text=(
            "Eduardo Henrique de Souza Santos\n"
            "Mateus Martins Serra\n"
            "Pedro Henrique Camilo Soares")).pack(anchor="w")

    def ao_mostrar(self):
        self.var_dif.set(self.app.config["dificuldade"])
        self.var_auto.set(self.app.config["aceleracao_automatica"])
        self.var_fx.set(self.app.config["efeitos_visuais"])
        self.var_som.set(self.app.config["som"])
        self.var_msg.set("")

    def _salvar(self):
        self.app.config["dificuldade"] = self.var_dif.get()
        self.app.config["aceleracao_automatica"] = bool(self.var_auto.get())
        self.app.config["efeitos_visuais"] = bool(self.var_fx.get())
        self.app.config["som"] = bool(self.var_som.get())
        self.app.salvar()
        self.var_msg.set("Configurações salvas.")

    def _testar_som(self):
        """Toca o áudio do personagem escolhido, para conferir se o som funciona."""
        self.app.som.ativo = True
        if self.app.som.tocar_personagem(self.app.perfil.personagem):
            self.var_msg.set("Tocando o áudio de vitória do seu personagem...")
        else:
            self.var_msg.set("Não consegui tocar áudio neste sistema (o jogo segue sem som).")

    def _zerar_progresso(self):
        if messagebox.askyesno("Zerar progresso",
                               "Apagar créditos, melhorias, estatísticas e Sabatina?\n"
                               "(uma cópia fica em dados/perfil.json.bak)"):
            self.app.repo.apagar_perfil()
            self.app.perfil = Perfil()
            self.app.salvar()
            self.app.atualizar_status()
            self.var_msg.set("Progresso zerado.")

    def _limpar_ranking(self):
        if messagebox.askyesno("Limpar ranking", "Apagar todo o ranking?"):
            self.app.ranking = []
            self.app.repo.salvar_ranking([])
            self.var_msg.set("Ranking limpo.")
