"""Motor da corrida (lógica pura, sem Tkinter).

A interface apenas LÊ este estado e desenha. Nenhuma tecla move o kart em
pixels: as teclas alteram variáveis do veículo e `Corrida.atualizar(dt)`
aplica a física em METROS e SEGUNDOS (o Canvas converte para pixels).

Fluxo: contagem (3, 2, 1, GO) -> correndo -> encerrada.
"""
import math
import random
from dataclasses import dataclass, field

from . import configuracoes as cfg
from . import eventos, personagens, pistas

NITRO_GRATIS = 1          # cada corrida começa com 1 carga de nitro
NITRO_VMAX, NITRO_ACCEL = 1.40, 3.0
TURBO_VMAX, TURBO_ACCEL, TURBO_DURACAO = 1.25, 2.2, 3.0
RAIO_COLISAO_FAIXAS = 0.6  # distância (em faixas) para "bater" num obstáculo


@dataclass
class Mod:
    """Modificador temporário de potência (nitro, turbo, boost, combustível...)."""
    nome: str
    vmax: float
    accel: float
    t: float


@dataclass
class Mensagem:
    texto: str
    tipo: str          # "bom", "ruim" ou "info"
    quem: str          # "jogador", "rival" ou "ambos"
    t: float = 0.0


@dataclass
class Resultado:
    resultado: str                 # "vitoria", "derrota" ou "empate"
    pista_id: str
    personagem_id: str
    rival_id: str
    dificuldade: str
    tempo_jogador: float = None    # None = não cruzou a linha
    tempo_rival: float = None
    desvios: int = 0
    colisoes: int = 0
    pickups: int = 0
    creditos_ganhos: int = 0       # via PIX durante a prova
    creditos_perdidos: int = 0     # via imposto durante a prova
    consumidos: dict = field(default_factory=lambda: {"nitro": 0, "turbo": 0, "escudo": 0})
    largada_falsa: bool = False

    def vencedor(self):
        """Id do personagem que venceu (o do jogador ou o da CPU); None se empate."""
        if self.resultado == "vitoria":
            return self.personagem_id
        if self.resultado == "derrota":
            return self.rival_id
        return None


@dataclass
class Veiculo:
    personagem_id: str
    eh_cpu: bool
    accel: float
    vmax: float
    lane_rate: float
    nitro_dur: float
    penalidade_mult: float
    potencia: float = 1.0
    distancia: float = 0.0
    velocidade: float = 0.0
    faixa: float = 1.0
    faixa_alvo: int = 1
    acelerando: bool = False
    freando: bool = False
    nitro_cargas: int = NITRO_GRATIS
    turbo_cargas: int = 0
    escudos: int = 0
    nitro_de_pads: int = 0
    escudos_de_pads: int = 0
    stun_t: float = 0.0
    trava_faixa_t: float = 0.0
    invulneravel_t: float = 0.0
    atraso_largada: float = 0.0
    largada_falsa: bool = False
    ptr: int = 0
    mods: list = field(default_factory=list)
    tempo_chegada: float = None
    terminou: bool = False
    desvios: int = 0
    colisoes: int = 0
    pickups: int = 0
    creditos_ganhos: int = 0
    creditos_perdidos: int = 0
    nitro_usado: int = 0
    turbo_usado: int = 0
    escudos_usados: int = 0
    ia_decididos: dict = field(default_factory=dict)
    ia_espera: float = 0.0
    plano_nitro: float = 0.4
    plano_turbo: float = 0.3

    # ---- modificadores --------------------------------------------------
    def add_mod(self, nome, vmax, accel, t):
        for m in self.mods:
            if m.nome == nome:
                m.vmax, m.accel, m.t = vmax, accel, max(m.t, t)
                return
        self.mods.append(Mod(nome, vmax, accel, t))

    def tem_mod(self, nome):
        return any(m.nome == nome for m in self.mods)

    def mod_restante(self, nome):
        for m in self.mods:
            if m.nome == nome:
                return m.t
        return 0.0

    def mult_vmax(self):
        r = 1.0
        for m in self.mods:
            r *= m.vmax
        return max(0.5, min(1.75, r))

    def mult_accel(self):
        r = 1.0
        for m in self.mods:
            r *= m.accel
        return max(0.4, min(4.0, r))

    @property
    def kmh(self):
        return self.velocidade * cfg.MS_PARA_KMH


def criar_veiculo(personagem_id, melhorias=None, inventario=None, eh_cpu=False,
                  potencia=1.0):
    fis = personagens.atributos_fisicos(personagem_id, melhorias)
    inv = inventario or {}
    v = Veiculo(
        personagem_id=personagem_id, eh_cpu=eh_cpu,
        accel=fis["accel"], vmax=fis["vmax"], lane_rate=fis["lane_rate"],
        nitro_dur=fis["nitro_dur"], penalidade_mult=fis["penalidade_mult"],
        potencia=potencia,
    )
    if not eh_cpu:
        v.nitro_cargas = NITRO_GRATIS + max(0, int(inv.get("nitro", 0)))
        v.turbo_cargas = max(0, int(inv.get("turbo", 0)))
        v.escudos = max(0, int(inv.get("escudo", 0)))
    return v


class Corrida:
    """Uma arrancada: jogador x CPU (o outro personagem) numa pista."""

    def __init__(self, pista_id, personagem_id, dificuldade=cfg.DIFICULDADE_PADRAO,
                 melhorias=None, inventario=None, rng=None, aceleracao_automatica=False,
                 creditos_disponiveis=0):
        self.creditos_disponiveis = int(creditos_disponiveis)
        self.rng = rng or random.Random()
        self.pista = pistas.obter(pista_id)
        self.pista_id = pista_id
        self.comprimento = float(self.pista["comprimento"])
        self.dificuldade = dificuldade if dificuldade in cfg.DIFICULDADES else cfg.DIFICULDADE_PADRAO
        dif = cfg.DIFICULDADES[self.dificuldade]
        self.aceleracao_automatica = aceleracao_automatica
        melhorias = melhorias or {}

        rival_id = personagens.rival_de(personagem_id)
        escala = min(0.06, 0.01 * sum(int(x) for x in melhorias.values()))
        self.jogador = criar_veiculo(personagem_id, melhorias, inventario)
        self.rival = criar_veiculo(rival_id, None, None, eh_cpu=True,
                                   potencia=dif["cpu_potencia"] + escala)
        faixa_rival = self.rng.choice((0, 2))   # largam em faixas diferentes
        self.rival.faixa, self.rival.faixa_alvo = float(faixa_rival), faixa_rival
        self.rival.atraso_largada = self.rng.uniform(*dif["cpu_atraso_largada"])
        self.rival.plano_nitro = self.rng.uniform(0.25, 0.65)
        self.veiculos = (self.jogador, self.rival)
        self.reacao_cpu = dif["cpu_reacao"]

        self.obstaculos = pistas.gerar_obstaculos(pista_id, self.rng)
        self.estado = "contagem"       # contagem, correndo, encerrada
        self.pausada = False
        self.t_total = 0.0
        self.t_corrida = 0.0
        self.mensagens = []
        self.eventos_ocorridos = []
        self.visual = None             # {"tipo": "apagao", "t": s}
        self.proximo_evento = self.rng.uniform(7.0, 11.0)
        self.resultado_final = None
        self.tocados = {}              # (obstaculo.id, idx_veiculo) -> True
        self._inventario_inicial = dict(inventario or {})

    # ------------------------------------------------------------ comandos
    def acelerar(self, ligado):
        self.jogador.acelerando = bool(ligado)

    def freiar(self, ligado):
        self.jogador.freando = bool(ligado)

    def mudar_faixa(self, delta):
        v = self.jogador
        if self.estado == "encerrada" or self.pausada or v.trava_faixa_t > 0:
            return
        v.faixa_alvo = max(0, min(cfg.NUM_FAIXAS - 1, v.faixa_alvo + int(delta)))

    def usar_nitro(self, v=None):
        v = v or self.jogador
        if self.estado != "correndo" or self.pausada:
            return False
        if v.nitro_cargas <= 0 or v.tem_mod("nitro"):
            return False
        v.nitro_cargas -= 1
        v.nitro_usado += 1
        v.add_mod("nitro", NITRO_VMAX, NITRO_ACCEL, v.nitro_dur)
        self._msg(v, "NITRO! Pé na tábua e fé no motor!", "bom")
        return True

    def usar_turbo(self, v=None):
        v = v or self.jogador
        if self.estado != "correndo" or self.pausada:
            return False
        if v.turbo_cargas <= 0 or v.tem_mod("turbo"):
            return False
        v.turbo_cargas -= 1
        v.turbo_usado += 1
        v.add_mod("turbo", TURBO_VMAX, TURBO_ACCEL, TURBO_DURACAO)
        self._msg(v, "TURBO acionado! Aprovado em regime de urgência.", "bom")
        return True

    def pausar(self, ligado=None):
        if self.estado == "encerrada":
            return
        self.pausada = (not self.pausada) if ligado is None else bool(ligado)

    # ------------------------------------------------------------ consultas
    def numero_contagem(self):
        """'3', '2', '1', 'GO!' (curto, logo após a largada) ou None."""
        if self.estado == "contagem":
            restante = cfg.TEMPO_CONTAGEM - self.t_total
            return str(max(1, min(3, math.ceil(restante))))
        if self.estado == "correndo" and self.t_corrida < 0.8:
            return "GO!"
        return None

    def progresso(self, v):
        return max(0.0, min(1.0, v.distancia / self.comprimento))

    def posicao_jogador(self):
        if self.jogador.distancia >= self.rival.distancia:
            return 1
        return 2

    def diferenca_metros(self):
        """Positivo: jogador à frente do rival."""
        return self.jogador.distancia - self.rival.distancia

    def drenar_mensagens(self):
        msgs, self.mensagens = self.mensagens, []
        return msgs

    def _msg(self, v, texto, tipo, quem=None):
        if quem is None:
            quem = "rival" if v is self.rival else "jogador"
        self.mensagens.append(Mensagem(texto, tipo, quem, self.t_total))

    # --------------------------------------------------------- atualização
    def atualizar(self, dt):
        """Avança a simulação em `dt` segundos. Retorna True se terminou."""
        if self.estado == "encerrada":
            return True
        if self.pausada:
            return False
        dt = max(0.0, min(float(dt), cfg.DT_MAXIMO))
        while dt > 1e-9 and self.estado != "encerrada":
            passo = min(dt, cfg.PASSO_FISICA)
            self._passo(passo)
            dt -= passo
        return self.estado == "encerrada"

    def _passo(self, dt):
        self.t_total += dt
        if self.estado == "contagem":
            if self.jogador.acelerando and not self.jogador.largada_falsa:
                self.jogador.largada_falsa = True
            if self.t_total >= cfg.TEMPO_CONTAGEM:
                self._largar()
            return
        self.t_corrida += dt
        if self.visual:
            self.visual["t"] -= dt
            if self.visual["t"] <= 0:
                self.visual = None
        for v in self.veiculos:
            if v.eh_cpu:
                self._ia(v, dt)
            self._fisica(v, dt)
        self._eventos_aleatorios(dt)
        self._checar_chegada()

    def _largar(self):
        self.estado = "correndo"
        self.t_corrida = 0.0
        j = self.jogador
        if self.aceleracao_automatica:
            j.acelerando = True
        if j.largada_falsa:
            j.stun_t = cfg.PENALIDADE_LARGADA_FALSA
            self._msg(j, "LARGADA FALSA! Motor afogado por 0,8 s.", "ruim")
        fala = personagens.fala_aleatoria(j.personagem_id, "largada", self.rng)
        self._msg(j, fala, "info")

    # ---- física ---------------------------------------------------------
    def _fisica(self, v, dt):
        if v.terminou:
            return
        if self.aceleracao_automatica and not v.eh_cpu:
            v.acelerando = True
        for m in v.mods:
            m.t -= dt
        v.mods = [m for m in v.mods if m.t > 0]
        v.invulneravel_t = max(0.0, v.invulneravel_t - dt)
        v.trava_faixa_t = max(0.0, v.trava_faixa_t - dt)

        elastico = 1.0
        if v.eh_cpu:
            dif = v.distancia - self.jogador.distancia
            if dif > 160:
                elastico = 0.97
            elif dif < -160:
                elastico = 1.03
        vmax = v.vmax * v.mult_vmax() * v.potencia * elastico
        acc = v.accel * v.mult_accel() * v.potencia

        pode = (not v.eh_cpu) or self.t_corrida >= v.atraso_largada
        if v.stun_t > 0:
            v.stun_t -= dt
            v.velocidade = max(0.0, v.velocidade - 30.0 * dt)
        elif v.freando and not v.eh_cpu:
            v.velocidade = max(0.0, v.velocidade - 28.0 * dt)
        elif v.acelerando and pode:
            if v.velocidade < vmax:
                v.velocidade += acc * (1.0 - v.velocidade / vmax) * dt
        else:
            v.velocidade = max(0.0, v.velocidade - 7.0 * dt)
        if v.velocidade > vmax:
            v.velocidade = max(vmax, v.velocidade - 14.0 * dt)

        # faixa (suave)
        alvo = float(v.faixa_alvo)
        passo_faixa = v.lane_rate * dt
        if abs(alvo - v.faixa) <= passo_faixa:
            v.faixa = alvo
        else:
            v.faixa += passo_faixa if alvo > v.faixa else -passo_faixa

        anterior = v.distancia
        v.distancia += v.velocidade * dt
        self._colisoes(v, anterior, v.distancia)

    def _colisoes(self, v, anterior, nova):
        idx = 0 if v is self.jogador else 1
        obs = self.obstaculos
        while v.ptr < len(obs) and obs[v.ptr].distancia <= nova:
            o = obs[v.ptr]
            v.ptr += 1
            if o.distancia < anterior:
                continue
            if abs(v.faixa - o.faixa) < RAIO_COLISAO_FAIXAS:
                self._aplicar(v, o)
            elif (not eventos.eh_positivo(o.tipo) and not v.eh_cpu
                  and abs(v.faixa - o.faixa) < 1.6):
                v.desvios += 1   # passou raspando (faixa vizinha)

    def _penalizar(self, v, vel_mult=1.0, stun=0.0):
        f = v.penalidade_mult
        v.velocidade *= 1.0 - (1.0 - vel_mult) * f
        v.stun_t = max(v.stun_t, stun * f)

    def _aplicar(self, v, o):
        t = eventos.TIPOS[o.tipo]
        ef = t["efeito"]
        nome_v = personagens.obter(v.personagem_id)["nome"]
        if t["positivo"]:
            self._aplicar_positivo(v, t, ef, nome_v)
            return
        # ---- negativo
        if v.invulneravel_t > 0:
            return
        if v.escudos > 0:
            v.escudos -= 1
            v.escudos_usados += 1
            self._msg(v, f"ESCUDO! Barrou {t['nome']}.", "bom")
            if not v.eh_cpu:
                v.desvios += 1
            v.invulneravel_t = 0.4
            return
        v.colisoes += 1
        v.invulneravel_t = 0.5
        self._penalizar(v, ef.get("vel_mult", 1.0), ef.get("stun", 0.0))
        if ef.get("deriva"):
            v.trava_faixa_t = 0.7
            v.faixa_alvo = max(0, min(2, v.faixa_alvo + self.rng.choice((-1, 1))))
        if ef.get("cancela_nitro"):
            v.mods = [m for m in v.mods if m.nome != "nitro"]
        if ef.get("creditos") and not v.eh_cpu:
            perda = min(-ef["creditos"], self._creditos_exposto(v))
            v.creditos_perdidos += perda
        if v.eh_cpu:
            self._msg(v, f"{nome_v} caiu em: {t['nome']}.", "info", "rival")
        else:
            texto = self.rng.choice(t["mensagens"])
            if self.rng.random() < 0.35:
                texto = personagens.fala_aleatoria(v.personagem_id, "batida", self.rng)
            self._msg(v, f"{t['nome']}: {texto}", "ruim")

    def _creditos_exposto(self, v):
        """Créditos que o imposto ainda pode cobrar (saldo + PIX - já cobrado)."""
        return max(0, self.creditos_disponiveis + v.creditos_ganhos - v.creditos_perdidos)

    def _aplicar_positivo(self, v, t, ef, nome_v):
        v.pickups += 1
        efeito = ef
        mensagens = t["mensagens"]
        tipo_msg = "bom"
        if "chance_cumprir" in t and self.rng.random() >= t["chance_cumprir"]:
            efeito = t["efeito_descumprida"]
            mensagens = t["mensagens_descumprida"]
            tipo_msg = "info"
        if "boost" in efeito:
            dur, mult = efeito["boost"]
            v.add_mod("boost", mult, 1.8, dur)
        if "vel_mult" in efeito:
            v.velocidade *= efeito["vel_mult"]
        if efeito.get("creditos") and not v.eh_cpu:
            v.creditos_ganhos += efeito["creditos"]
        if efeito.get("escudo"):
            v.escudos += efeito["escudo"]
            v.escudos_de_pads += efeito["escudo"]
        if efeito.get("nitro"):
            v.nitro_cargas += efeito["nitro"]
            v.nitro_de_pads += efeito["nitro"]
        if v.eh_cpu:
            self._msg(v, f"{nome_v} pegou {t['nome']}.", "info", "rival")
        else:
            self._msg(v, f"{t['nome']}: {self.rng.choice(mensagens)}", tipo_msg)

    # ---- eventos aleatórios ----------------------------------------------
    def _eventos_aleatorios(self, dt):
        self.proximo_evento -= dt
        if self.proximo_evento > 0:
            return
        self.proximo_evento = self.rng.uniform(7.0, 12.0)
        if self.t_corrida > 0 and self.comprimento - max(
                self.jogador.distancia, self.rival.distancia) < 120:
            return  # sem eventos na reta final
        eid = self.rng.choice(list(eventos.EVENTOS_ALEATORIOS))
        self.disparar_evento(eid)

    def disparar_evento(self, eid):
        ev = eventos.EVENTOS_ALEATORIOS[eid]
        self.eventos_ocorridos.append(eid)
        if ev["alvo"] == "ambos":
            alvos = list(self.veiculos)
        elif ev["alvo"] == "lider":
            alvos = [max(self.veiculos, key=lambda x: x.distancia)]
        elif ev["alvo"] == "jogador":
            alvos = [self.jogador]
        else:
            alvos = [self.rng.choice(self.veiculos)]
        mod = ev.get("mod")
        for v in alvos:
            if mod:
                v.add_mod("ev_" + eid, mod["vmax"], mod["accel"], mod["duracao"])
            if ev.get("creditos") and not v.eh_cpu:
                v.creditos_ganhos += ev["creditos"]
        if ev.get("visual"):
            self.visual = {"tipo": ev["visual"], "t": ev.get("duracao_visual", 3.0)}
        self.mensagens.append(Mensagem(ev["mensagem"], ev["tipo"], "ambos", self.t_total))

    # ---- IA da CPU ---------------------------------------------------------
    def _obstaculos_em(self, faixa, d0, d1):
        return [o for o in self.obstaculos
                if o.faixa == faixa and d0 <= o.distancia <= d1]

    def _faixa_segura(self, faixa, centro):
        return not any(not eventos.eh_positivo(o.tipo)
                       for o in self._obstaculos_em(faixa, centro - 14, centro + 14))

    def _ia(self, v, dt):
        v.acelerando = True
        frac = v.distancia / self.comprimento
        if v.nitro_cargas > 0 and frac >= v.plano_nitro and not v.tem_mod("nitro"):
            self.usar_nitro(v)
        v.ia_espera -= dt
        if v.ia_espera > 0 or v.trava_faixa_t > 0:
            return
        v.ia_espera = 0.1
        alcance = 22 + v.velocidade * 1.1
        proximos = [o for o in self.obstaculos
                    if 0 < o.distancia - v.distancia < alcance]
        for o in proximos:
            if o.id in v.ia_decididos or abs(o.faixa - v.faixa_alvo) > 0:
                continue
            positivo = eventos.eh_positivo(o.tipo)
            if positivo:
                v.ia_decididos[o.id] = True
                continue
            reage = self.rng.random() < self.reacao_cpu
            v.ia_decididos[o.id] = reage
            if not reage:
                continue
            opcoes = [f for f in (v.faixa_alvo - 1, v.faixa_alvo + 1)
                      if 0 <= f < cfg.NUM_FAIXAS and self._faixa_segura(f, o.distancia)]
            if opcoes:
                v.faixa_alvo = self.rng.choice(opcoes)
            break
        else:
            # sem ameaça: às vezes vai atrás de um item bom ao lado
            for o in proximos:
                if (o.id in v.ia_decididos or not eventos.eh_positivo(o.tipo)
                        or abs(o.faixa - v.faixa_alvo) != 1):
                    continue
                v.ia_decididos[o.id] = True
                if self.rng.random() < 0.5 and self._faixa_segura(o.faixa, o.distancia):
                    v.faixa_alvo = o.faixa
                break

    # ---- chegada -----------------------------------------------------------
    def _checar_chegada(self):
        for v in self.veiculos:
            if not v.terminou and v.distancia >= self.comprimento:
                excesso = v.distancia - self.comprimento
                v.tempo_chegada = max(0.0, self.t_corrida - excesso / max(v.velocidade, 0.1))
                v.terminou = True
        if self.jogador.terminou or self.rival.terminou:
            self._encerrar()

    def _encerrar(self):
        self.estado = "encerrada"
        j, r = self.jogador, self.rival
        if j.terminou and r.terminou:
            if abs(j.tempo_chegada - r.tempo_chegada) <= cfg.EMPATE_SEGUNDOS:
                res = "empate"
            else:
                res = "vitoria" if j.tempo_chegada < r.tempo_chegada else "derrota"
        else:
            res = "vitoria" if j.terminou else "derrota"
        self.resultado_final = Resultado(
            resultado=res, pista_id=self.pista_id,
            personagem_id=j.personagem_id, rival_id=r.personagem_id,
            dificuldade=self.dificuldade,
            tempo_jogador=j.tempo_chegada, tempo_rival=r.tempo_chegada,
            desvios=j.desvios, colisoes=j.colisoes, pickups=j.pickups,
            creditos_ganhos=j.creditos_ganhos, creditos_perdidos=j.creditos_perdidos,
            consumidos={
                "nitro": max(0, j.nitro_usado - NITRO_GRATIS - j.nitro_de_pads),
                "turbo": j.turbo_usado,
                "escudo": max(0, j.escudos_usados - j.escudos_de_pads),
            },
            largada_falsa=j.largada_falsa,
        )

    def resultado(self):
        return self.resultado_final
