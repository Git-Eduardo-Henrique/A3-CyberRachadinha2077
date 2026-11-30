"""Desenho da tela de corrida no Canvas (pseudo-3D, vista de trás do kart).

A conversão é: metros do jogo -> perspectiva -> pixels.
    dz = distância (m) à frente do jogador
    p  = 1 / (1 + dz / PROFUNDIDADE)   (1 = perto da câmera, ~0 = horizonte)
O Canvas só LÊ o estado de `Corrida`; nada aqui altera a física.
"""
import math

from . import arte, eventos, personagens
from . import configuracoes as cfg
from .tema import COR, misturar

PROFUNDIDADE = 55.0
ALCANCE = 380.0          # até onde (m) desenhamos o mundo
LARGURA_BANDA = 20.0     # listras do chão (m)
OUTDOORS = ["PROMESSAS S.A.", "OBRA DO POVO", "PIX 2077", "VOTE EM MIM",
            "IMPOSTO ZERO*", "*TERMOS E CONDIÇÕES"]


def formatar_tempo(segundos):
    if segundos is None:
        return "--.--"
    return "%05.2f" % segundos


class CenaCorrida:
    def __init__(self, fontes, efeitos=True):
        self.f = fontes
        self.efeitos = efeitos

    # ------------------------------------------------------------ geometria
    def _geometria(self, w, h):
        self.w, self.h = w, h
        self.hor = h * 0.34
        self.y_jog = h * 0.84
        self.cx = w / 2.0
        self.meia_estrada = w * 0.33
        self.larg_faixa = 2 * self.meia_estrada / cfg.NUM_FAIXAS

    def _p(self, dz):
        return 1.0 / (1.0 + dz / PROFUNDIDADE)

    def _y(self, p):
        return self.hor + (self.y_jog - self.hor) * p

    def _x_faixa(self, faixa, p):
        return self.cx + (faixa - 1.0) * self.larg_faixa * p

    # --------------------------------------------------------------- desenhar
    def desenhar(self, c, w, h, corrida, toasts, nome_jogador="Piloto"):
        self._geometria(w, h)
        c.delete("all")
        j, r = corrida.jogador, corrida.rival
        pista = corrida.pista
        pal = pista["paleta"]
        t = corrida.t_total

        arte.horizonte(c, w, self.hor, pista, deslocamento=j.distancia * 0.25, t=t)
        self._chao_e_estrada(c, j.distancia, pal)
        self._faixas(c, j.distancia, pal)
        self._chegada(c, corrida, pal)
        self._beira(c, j.distancia, pista, pal)
        self._objetos(c, corrida)
        self._efeitos(c, corrida, t)
        self._hud(c, corrida, toasts, nome_jogador)
        if corrida.estado == "contagem" or corrida.numero_contagem() == "GO!":
            self._contagem(c, corrida)
        if corrida.pausada:
            self._pausa(c)
        if corrida.estado == "encerrada":
            self._fim(c, corrida)

    # ------------------------------------------------------ estrada e chão
    def _chao_e_estrada(self, c, dist, pal):
        w, h = self.w, self.h
        c.create_rectangle(0, self.hor, w, h, fill=pal["chao"], outline="")
        resto = dist % LARGURA_BANDA
        indice0 = int(dist // LARGURA_BANDA)
        n = int((ALCANCE + 40) / LARGURA_BANDA) + 1
        for i in range(n - 1, -1, -1):   # do fundo para frente
            dz0 = max(-16.0, i * LARGURA_BANDA - resto)
            dz1 = (i + 1) * LARGURA_BANDA - resto
            if dz1 <= -16.0:
                continue
            p0, p1 = self._p(dz0), self._p(dz1)
            y0, y1 = self._y(p0), self._y(p1)
            par = (indice0 + i) % 2 == 0
            if par:
                faixa_perspectiva(c, 0, w, y0, 0, w, y1, misturar(pal["chao"], pal["destaque"], 0.07))
            hw0, hw1 = self.meia_estrada * p0, self.meia_estrada * p1
            cor_estrada = misturar(pal["estrada"], "#FFFFFF", 0.05 if par else 0.0)
            faixa_perspectiva(c, self.cx - hw0, self.cx + hw0, y0, self.cx - hw1, self.cx + hw1, y1,
                              cor_estrada)
            borda = pal["borda"] if par else "#FFFFFF"
            for lado in (-1, 1):
                a0 = self.cx + lado * hw0
                a1 = self.cx + lado * hw1
                b0 = self.cx + lado * hw0 * 1.07
                b1 = self.cx + lado * hw1 * 1.07
                c.create_polygon(a0, y0, b0, y0, b1, y1, a1, y1, fill=borda, outline="")

    def _faixas(self, c, dist, pal):
        resto = dist % 14.0
        for i in range(0, int(ALCANCE / 14.0)):
            if i % 2:
                continue
            dz0 = max(-16.0, i * 14.0 - resto)
            dz1 = i * 14.0 + 7.0 - resto
            if dz1 <= dz0:
                continue
            p0, p1 = self._p(dz0), self._p(dz1)
            y0, y1 = self._y(p0), self._y(p1)
            for b in (-0.5, 0.5):
                x0 = self.cx + b * self.larg_faixa * p0
                x1 = self.cx + b * self.larg_faixa * p1
                e0, e1 = 2.2 * p0, 1.2 * p1
                c.create_polygon(x0 - e0, y0, x0 + e0, y0, x1 + e1, y1, x1 - e1, y1,
                                 fill=pal["faixa"], outline="")

    def _chegada(self, c, corrida, pal):
        dz = corrida.comprimento - corrida.jogador.distancia
        if not (-12 < dz < ALCANCE):
            return
        p0, p1 = self._p(max(-16.0, dz)), self._p(dz + 6.0)
        y0, y1 = self._y(p0), self._y(p1)
        n = 12
        for col in range(n):
            if col % 2 == 0:
                fa, fb = -1 + 2.0 * col / n, -1 + 2.0 * (col + 1) / n
            else:
                fa, fb = -1 + 2.0 * col / n, -1 + 2.0 * (col + 1) / n
            cor = "#FFFFFF" if col % 2 == 0 else "#111111"
            c.create_polygon(self.cx + fa * self.meia_estrada * p0, y0,
                             self.cx + fb * self.meia_estrada * p0, y0,
                             self.cx + fb * self.meia_estrada * p1, y1,
                             self.cx + fa * self.meia_estrada * p1, y1, fill=cor, outline="")
        if dz < 200:
            for lado in (-1, 1):
                xp = self.cx + lado * self.meia_estrada * p0 * 1.12
                c.create_rectangle(xp - 5 * p0, y0 - 150 * p0, xp + 5 * p0, y0, fill="#B9C3E8", outline="")
            c.create_rectangle(self.cx - self.meia_estrada * p0 * 1.12, y0 - 150 * p0,
                               self.cx + self.meia_estrada * p0 * 1.12, y0 - 112 * p0,
                               fill="#0B1030", outline=COR["amarelo"], width=2)
            if p0 > 0.2:
                c.create_text(self.cx, y0 - 131 * p0, text="CHEGADA", fill=COR["amarelo"],
                              font=(self.f["hud"][0], max(8, int(26 * p0)), "bold"))

    def _beira(self, c, dist, pista, pal):
        passo = 30.0
        k0 = int(dist // passo) + 1
        itens = []
        for k in range(k0, k0 + int(ALCANCE / passo) + 2):
            dz = k * passo - dist
            if 2 < dz < ALCANCE:
                itens.append((dz, k))
        for dz, k in sorted(itens, reverse=True):
            p = self._p(dz)
            y = self._y(p)
            for lado in (-1, 1):
                x = self.cx + lado * self.meia_estrada * p * 1.5
                if k % 5 == 0 and lado == (1 if (k // 5) % 2 else -1):
                    arte.outdoor(c, x, y, p * 1.1, OUTDOORS[(k // 5) % len(OUTDOORS)], pal["destaque"])
                else:
                    arte.beira(c, pista["cenario"], x, y, p * 1.1, lado, k + (3 if lado > 0 else 0), pal)

    # --------------------------------------------------------- objetos
    def _objetos(self, c, corrida):
        j, r = corrida.jogador, corrida.rival
        lista = []
        for o in corrida.obstaculos:
            dz = o.distancia - j.distancia
            if 0 < dz < ALCANCE:
                lista.append((dz, "obs", o))
        dzr = r.distancia - j.distancia
        if -16 < dzr < ALCANCE:
            lista.append((dzr, "rival", r))
        lista.append((0.0, "jogador", j))
        for dz, tipo, obj in sorted(lista, key=lambda it: -it[0]):
            p = self._p(dz)
            y = self._y(p)
            if tipo == "obs":
                x = self._x_faixa(obj.faixa, p)
                arte.obstaculo(c, obj.tipo, x, y, self.larg_faixa * p / 150.0)
            elif tipo == "rival":
                x = self._x_faixa(obj.faixa, p)
                self._kart(c, obj, x, y, p)
            else:
                balanco = math.sin(corrida.t_total * 38) * 1.6 if obj.velocidade > 5 else 0.0
                x = self._x_faixa(obj.faixa, 1.0)
                self._kart(c, obj, x, y + balanco, 1.0)

    def _kart(self, c, v, x, y, p):
        esc = self.larg_faixa * p * 0.52 / 100.0
        piscar = v.invulneravel_t > 0.3 and int(v.invulneravel_t * 20) % 2 == 0
        arte.kart_traseiro(c, x, y, esc, v.personagem_id, escudo=v.escudos > 0,
                           chama=v.tem_mod("nitro") or v.tem_mod("turbo") or v.tem_mod("boost"),
                           deriva=v.trava_faixa_t > 0, piscar=piscar)
        if v.eh_cpu and esc > 0.3:
            nome = personagens.obter(v.personagem_id)["nome"]
            c.create_text(x, y - 128 * esc, text=nome, fill=COR["suave"], font=self.f["hud_p"])

    # --------------------------------------------------------- efeitos
    def _efeitos(self, c, corrida, t):
        j = corrida.jogador
        w, h = self.w, self.h
        fracao = j.velocidade / max(1.0, j.vmax * 1.2)
        if self.efeitos and (fracao > 0.7 or j.tem_mod("nitro")):
            n = 10 if j.tem_mod("nitro") else 6
            for i in range(n):
                ang = (i * 2.399 + int(t * 14) * 0.37) % (2 * math.pi)
                if not 0.2 < ang < 2.94:
                    continue  # só linhas para baixo (lado da estrada)
                r0 = h * (0.12 + ((i * 53 + int(t * 20)) % 17) / 90.0)
                r1 = r0 + h * 0.2
                c.create_line(self.cx + r0 * math.cos(ang) * 1.6, self.hor + r0 * math.sin(ang) * 0.8 - 20,
                              self.cx + r1 * math.cos(ang) * 1.6, self.hor + r1 * math.sin(ang) * 0.8 - 20,
                              fill=COR["ciano"] if j.tem_mod("nitro") else "#9FB0E8", width=2)
        if j.invulneravel_t > 0.3:
            c.create_rectangle(4, 4, w - 4, h - 4, fill="", outline=COR["vermelho"], width=6)
        if j.tem_mod("boost") or j.tem_mod("turbo"):
            c.create_rectangle(4, 4, w - 4, h - 4, fill="", outline=COR["amarelo"], width=3)
        vis = corrida.visual
        if vis and vis["tipo"] == "apagao" and self.efeitos:
            esc = "#02030A"
            c.create_rectangle(0, 0, w, self.y_jog - 150, fill=esc, outline="")
            c.create_rectangle(0, self.y_jog - 150, self.cx - 190, h, fill=esc, outline="")
            c.create_rectangle(self.cx + 190, self.y_jog - 150, w, h, fill=esc, outline="")
            c.create_text(self.cx, h * 0.26, text="APAGÃO", fill=COR["amarelo"], font=self.f["hud_g"])
        elif vis and vis["tipo"] == "fakenews" and self.efeitos:
            for i in range(7):
                y = ((i * 97 + int(t * 9) * 41) % int(h))
                c.create_rectangle(0, y, w, y + 6 + (i % 3) * 3,
                                   fill=[COR["magenta"], COR["ciano"], COR["amarelo"]][(i + int(t * 9)) % 3],
                                   outline="")
            c.create_text(self.cx, h * 0.26, text="FAKE NEWS!", fill="#FFFFFF", font=self.f["hud_g"])

    # --------------------------------------------------------------- HUD
    def _painel(self, c, x1, y1, x2, y2, cor=None):
        c.create_rectangle(x1, y1, x2, y2, fill="#050816", outline=cor or COR["borda"], width=2)

    def _hud(self, c, corrida, toasts, nome_jogador):
        w, h = self.w, self.h
        j, r = corrida.jogador, corrida.rival
        pj = personagens.obter(j.personagem_id)
        pr = personagens.obter(r.personagem_id)
        f = self.f
        # topo esquerdo: pista e posição
        self._painel(c, 10, 10, 250, 66, pj["neon"])
        c.create_text(20, 22, text=corrida.pista["nome"].upper(), fill=COR["texto"], font=f["hud_p"],
                      anchor="w")
        pos = corrida.posicao_jogador()
        c.create_text(20, 46, text=f"{pos}º LUGAR", fill=COR["verde"] if pos == 1 else COR["laranja"],
                      font=f["hud"], anchor="w")
        # tempo
        self._painel(c, w - 170, 10, w - 10, 66, COR["ciano"])
        c.create_text(w - 20, 28, text="TEMPO", fill=COR["suave"], font=f["hud_p"], anchor="e")
        c.create_text(w - 20, 49, text=formatar_tempo(corrida.t_corrida) + " s", fill=COR["ciano"],
                      font=f["hud"], anchor="e")
        # barra de progresso
        x1, x2, yb = w * 0.30, w * 0.70, 26
        c.create_rectangle(x1, yb - 4, x2, yb + 4, fill="#12183A", outline=COR["borda"])
        c.create_text(x2 + 8, yb, text="|", fill=COR["amarelo"], font=f["hud"])
        for v, info in ((r, pr), (j, pj)):
            xv = x1 + (x2 - x1) * corrida.progresso(v)
            c.create_oval(xv - 7, yb - 7, xv + 7, yb + 7, fill=info["cor"], outline="#FFFFFF", width=2)
        c.create_text((x1 + x2) / 2, yb + 18, text=f"{int(j.distancia)} / {int(corrida.comprimento)} m",
                      fill=COR["suave"], font=f["hud_p"])
        # velocidade (embaixo à esquerda)
        self._painel(c, 10, h - 100, 250, h - 10, pj["neon"])
        c.create_text(24, h - 78, text="KM/H", fill=COR["suave"], font=f["hud_p"], anchor="w")
        c.create_text(24, h - 46, text=str(int(j.kmh)), fill=COR["texto"], font=f["hud_g"], anchor="w")
        frac = max(0.0, min(1.0, j.velocidade / (j.vmax * 1.5)))
        c.create_rectangle(130, h - 52, 240, h - 40, fill="#12183A", outline=COR["borda"])
        c.create_rectangle(130, h - 52, 130 + 110 * frac, h - 40,
                           fill=COR["amarelo"] if j.tem_mod("nitro") else pj["neon"], outline="")
        c.create_text(24, h - 22, text="N nitro  T turbo", fill=COR["suave"], font=f["hud_p"], anchor="w")
        # itens (embaixo à direita)
        self._painel(c, w - 260, h - 100, w - 10, h - 10, COR["ciano"])
        itens = (
            ("NITRO", j.nitro_cargas, COR["ciano"], j.tem_mod("nitro")),
            ("TURBO", j.turbo_cargas, COR["laranja"], j.tem_mod("turbo")),
            ("ESCUDO", j.escudos, COR["azul"], False),
        )
        for i, (nome, qtd, cor, ativo) in enumerate(itens):
            yy = h - 82 + i * 24
            c.create_text(w - 246, yy, text=nome, fill=cor, font=f["hud_p"], anchor="w")
            c.create_text(w - 150, yy, text="x" + str(qtd), fill=COR["texto"], font=f["hud"], anchor="w")
            if ativo:
                c.create_text(w - 24, yy, text="ATIVO", fill=COR["amarelo"], font=f["hud_p"], anchor="e")
        # diferença para o rival
        dif = corrida.diferenca_metros()
        txt = f"VOCÊ +{int(dif)} m" if dif >= 0 else f"RIVAL +{int(-dif)} m"
        if dif >= 16:
            txt += f"  •  {pr['nome']} atrás"
        c.create_text(self.cx, h - 20, text=txt, fill=COR["verde"] if dif >= 0 else COR["laranja"],
                      font=f["hud"])
        # indicadores do rival fora da tela
        dzr = r.distancia - j.distancia
        if dzr >= ALCANCE:
            c.create_polygon(self.cx - 10, self.hor + 22, self.cx + 10, self.hor + 22, self.cx, self.hor + 8,
                             fill=pr["neon"], outline="")
            c.create_text(self.cx, self.hor + 34, text=f"{pr['nome']} {int(dzr)} m", fill=pr["neon"],
                          font=f["hud_p"])
        # mensagens
        for i, (texto, tipo, _) in enumerate(toasts[-3:]):
            y = 86 + i * 34
            cor = {"bom": COR["verde"], "ruim": COR["vermelho"], "info": COR["ciano"]}.get(tipo, COR["texto"])
            largura = min(w - 40, 14 + len(texto) * 7.4)
            c.create_rectangle(self.cx - largura / 2, y - 14, self.cx + largura / 2, y + 14,
                               fill="#050816", outline=cor, width=2)
            c.create_text(self.cx, y, text=texto, fill=cor, font=f["hud_p"], width=int(w - 60))

    def _contagem(self, c, corrida):
        n = corrida.numero_contagem()
        if not n:
            return
        cx, cy = self.cx, self.h * 0.38
        cores = {"3": COR["vermelho"], "2": COR["laranja"], "1": COR["amarelo"], "GO!": COR["verde"]}
        if n != "GO!":
            c.create_rectangle(cx - 70, cy - 70, cx + 70, cy + 70, fill="#050816", outline=COR["borda"], width=3)
        c.create_text(cx, cy, text=n, fill=cores[n], font=self.f["hud_gg"])
        if n != "GO!":
            for i, ligada in enumerate(("3", "2", "1")):
                aceso = int(n) <= int(ligada)
                c.create_oval(cx - 48 + i * 36, cy + 82, cx - 24 + i * 36, cy + 106,
                              fill=cores[ligada] if aceso else "#1B2248", outline="")
            c.create_text(cx, cy + 128, text="Segure ESPAÇO só no verde!", fill=COR["suave"], font=self.f["hud_p"])

    def _pausa(self, c):
        c.create_rectangle(0, 0, self.w, self.h, fill="#02030A", outline="")
        c.create_text(self.cx, self.h * 0.40, text="PAUSADO", fill=COR["amarelo"], font=self.f["titulo_gg"])
        c.create_text(self.cx, self.h * 0.52, text="P ou ESC para continuar  •  R para reiniciar",
                      fill=COR["texto"], font=self.f["normal"])

    def _fim(self, c, corrida):
        res = corrida.resultado()
        texto = {"vitoria": "VITÓRIA!", "derrota": "FIM DA PROVA", "empate": "FOTOFINISH: EMPATE!"}[res.resultado]
        cor = {"vitoria": COR["verde"], "derrota": COR["laranja"], "empate": COR["amarelo"]}[res.resultado]
        c.create_rectangle(0, self.h * 0.40, self.w, self.h * 0.56, fill="#050816", outline=cor, width=3)
        c.create_text(self.cx, self.h * 0.48, text=texto, fill=cor, font=self.f["titulo_gg"])


def faixa_perspectiva(c, x1a, x2a, ya, x1b, x2b, yb, fill):
    c.create_polygon(x1a, ya, x2a, ya, x2b, yb, x1b, yb, fill=fill, outline="")
