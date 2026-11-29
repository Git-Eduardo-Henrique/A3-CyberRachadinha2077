"""Motor de corrida independente da interface gráfica."""

from __future__ import annotations

import random

from src.pistas import PISTAS
from src.robos import Veiculo, outro_personagem


META_M = 400.0
EVENTOS = {
    "obras": ("Obra interminável", "Uma obra sem placa de entrega bloqueia a faixa."),
    "imposto": ("Imposto surpresa", "Uma taxa de conveniência apareceu no painel."),
    "cpi": ("CPI dos Parafusos", "A comissão quer ouvir o motor antes da largada."),
    "pix": ("Pix de campanha", "Um cashback de promessa pousou na pista."),
    "burocracia": ("Guichê 2077", "Seu documento precisa de autenticação holográfica."),
    "rachadinha": ("Rachadinha de Bytes", "Um rateio fictício de parafusos acionou a auditoria holográfica."),
    "discurso": ("Discurso Holográfico", "Um pronunciamento de 19 horas ocupou a faixa da direita."),
}
MARCADORES_EVENTO = (92.0, 177.0, 268.0, 337.0)


class Jogo:
    """Representa uma disputa do início ao fim, sem depender do Tkinter."""

    def __init__(self, personagem_id="luladroid", pista_id="brasilia", melhorias=None, rng=None):
        if personagem_id not in ("luladroid", "bolsotron"):
            raise ValueError("Escolha Luladroid ou BolsoTron.")
        if pista_id not in PISTAS:
            raise ValueError(f"Pista desconhecida: {pista_id}")
        self.rng = rng or random.Random()
        self.pista_id = pista_id
        self.pista = PISTAS[pista_id]
        melhorias = melhorias or {}
        self.jogador = Veiculo(
            personagem_id=personagem_id,
            turbo_nivel=int(melhorias.get("turbo", 0)),
            motor_nivel=int(melhorias.get("motor", 0)),
            nitro_restante=1 + int(melhorias.get("nitro", 0)),
            escudos=int(melhorias.get("escudos", 0)),
        )
        self.cpu = Veiculo(personagem_id=outro_personagem(personagem_id), nitro_restante=1)
        self.tempo = 0.0
        self.finalizada = False
        self.pausada = False
        self.evento_pendente = None
        self.eventos_ocorridos = []
        self._eventos_jogador = sorted(self.rng.sample(MARCADORES_EVENTO, 3))
        self._eventos_cpu = sorted(self.rng.sample(MARCADORES_EVENTO, 3))
        self._eventos_jogador_vistos = set()
        self._eventos_cpu_vistos = set()
        self._ultimo_evento_cpu = ""
        self._acelerando_cpu = True

    def atualizar(self, dt, acelerando=True):
        """Atualiza uma fração de segundo; devolve evento novo ou None."""
        if self.finalizada or self.pausada or self.evento_pendente:
            return None
        dt = min(0.1, max(0.0, float(dt)))
        if dt == 0:
            return None
        self.tempo += dt
        self._mover(self.jogador, dt, acelerando)
        self._mover(self.cpu, dt, self._acelerando_cpu, cpu=True)
        self._processar_eventos_cpu()
        if self.jogador.tempo_chegada is None and self.jogador.distancia_m >= META_M:
            self.jogador.distancia_m = META_M
            self.jogador.tempo_chegada = self.tempo
        if self.cpu.tempo_chegada is None and self.cpu.distancia_m >= META_M:
            self.cpu.distancia_m = META_M
            self.cpu.tempo_chegada = self.tempo
        if self.jogador.tempo_chegada is not None and self.cpu.tempo_chegada is not None:
            self.finalizada = True
            return None
        return self._detectar_evento_jogador()

    def _mover(self, veiculo, dt, acelerando, cpu=False):
        if veiculo.tempo_chegada is not None:
            return
        aderencia = float(self.pista["aderencia"])
        if acelerando:
            ganho = (11.4 + veiculo.motor_nivel * 0.8) * veiculo.definicao["aceleracao"] * aderencia
        else:
            ganho = -5.0
        if self.tempo < veiculo.nitro_ativo_ate:
            ganho += 8.5
        if self.tempo < veiculo.penalidade_ate:
            ganho -= 8.0
        velocidade_maxima = veiculo.definicao["velocidade_maxima"] + veiculo.turbo_nivel * 1.0
        veiculo.velocidade_ms = max(0.0, min(velocidade_maxima, veiculo.velocidade_ms + ganho * dt))
        veiculo.distancia_m += veiculo.velocidade_ms * dt
        if cpu:
            # A CPU acelera sempre, com pequenas variações para evitar corridas idênticas.
            self._acelerando_cpu = True

    def _detectar_evento_jogador(self):
        for marcador in self._eventos_jogador:
            if marcador not in self._eventos_jogador_vistos and self.jogador.distancia_m >= marcador:
                self._eventos_jogador_vistos.add(marcador)
                chave = self.rng.choice(tuple(EVENTOS))
                titulo, descricao = EVENTOS[chave]
                self.evento_pendente = {
                    "id": chave,
                    "titulo": titulo,
                    "descricao": descricao,
                    "distancia_m": marcador,
                }
                self.eventos_ocorridos.append(dict(self.evento_pendente))
                return self.evento_pendente
        return None

    def _processar_eventos_cpu(self):
        for marcador in self._eventos_cpu:
            if marcador not in self._eventos_cpu_vistos and self.cpu.distancia_m >= marcador:
                self._eventos_cpu_vistos.add(marcador)
                if self.rng.random() < 0.55:
                    self.cpu.velocidade_ms *= 0.82
                else:
                    self.cpu.velocidade_ms = min(38.0, self.cpu.velocidade_ms + 1.8)

    def resolver_evento(self, escolha):
        if not self.evento_pendente:
            raise RuntimeError("Não há evento aguardando uma escolha.")
        evento = self.evento_pendente
        chave = evento["id"]
        mensagens = {
            "obras": {"desviar": ("Você desviou da obra antes do próximo aditivo.", -1.8), "atravessar": ("A suspensão trabalhou mais que a comissão.", -3.7)},
            "imposto": {"desviar": ("Taxa contestada: recurso protocolado em 4 vias.", -1.0), "atravessar": ("Imposto pago em parcelas de 0,2 segundos.", -2.7)},
            "cpi": {"desviar": ("O motor apresentou documentos e saiu liberado.", -0.5), "atravessar": ("A audiência foi prorrogada; o motor perdeu ritmo.", -2.0)},
            "pix": {"desviar": ("Cashback convertido em impulso eleitoral.", 2.0), "atravessar": ("Pix recebido: promessa entregue em velocidade.", 3.0)},
            "burocracia": {"desviar": ("Carimbo digital aprovado na 17ª tentativa.", -0.8), "atravessar": ("Fila preferencial: senha 2077-B.", -2.8)},
            "rachadinha": {"desviar": ("Auditoria concluída: eram só parafusos de fantasia.", -0.7), "atravessar": ("Os bytes foram rateados; o robô ficou sem torque.", -2.4)},
            "discurso": {"desviar": ("Você pegou a saída antes do próximo pronunciamento.", -0.5), "atravessar": ("O discurso ganhou segundo turno e tomou a faixa.", -2.2)},
        }
        if escolha == "escudo":
            if self.jogador.escudos <= 0:
                raise ValueError("Você não tem escudo disponível.")
            self.jogador.escudos -= 1
            texto, alteracao = "Escudo ativado: papelada e obstáculos ricochetearam.", 0.8
        elif escolha in mensagens.get(chave, {}):
            texto, alteracao = mensagens[chave][escolha]
        else:
            raise ValueError("Escolha inválida para este evento.")
        if alteracao < 0:
            self.jogador.velocidade_ms = max(0.0, self.jogador.velocidade_ms + alteracao)
            self.jogador.penalidade_ate = max(self.jogador.penalidade_ate, self.tempo + 1.0)
        else:
            self.jogador.velocidade_ms = min(40.0, self.jogador.velocidade_ms + alteracao)
        self.evento_pendente = None
        return texto

    def ativar_nitro(self):
        if self.finalizada:
            return False
        if self.jogador.nitro_restante <= 0:
            return False
        self.jogador.nitro_restante -= 1
        self.jogador.nitro_ativo_ate = self.tempo + 2.2
        return True

    def trocar_marcha(self):
        if self.finalizada or self.evento_pendente:
            return self.jogador.marcha
        self.jogador.marcha = self.jogador.marcha % 4 + 1
        self.jogador.velocidade_ms = min(40.0, self.jogador.velocidade_ms + 0.55)
        return self.jogador.marcha

    def alternar_pausa(self):
        if not self.finalizada and not self.evento_pendente:
            self.pausada = not self.pausada
        return self.pausada

    @property
    def progresso_jogador(self):
        return min(1.0, self.jogador.distancia_m / META_M)

    @property
    def resultado(self):
        if not self.finalizada:
            return None
        diferenca = self.jogador.tempo_chegada - self.cpu.tempo_chegada
        if abs(diferenca) <= 0.005:
            return "empate"
        return "vitoria" if diferenca < 0 else "derrota"

    @property
    def pontuacao(self):
        if not self.finalizada:
            return 0
        return max(100, int(1000 - self.jogador.tempo_chegada * 12 + self.jogador.distancia_m))
