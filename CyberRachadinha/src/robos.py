"""Modelos dos dois competidores de CyberRachadinha."""

from dataclasses import dataclass, field


PERSONAGENS = {
    "luladroid": {
        "nome": "Luladroid",
        "cor": "#25D99A",
        "neon": "#8CFFD6",
        "simbolo": "L",
        "aceleracao": 1.03,
        "velocidade_maxima": 37.0,
        "frase": "Companheiro, segura esse turbo!",
    },
    "bolsotron": {
        "nome": "BolsoTron",
        "cor": "#FFB547",
        "neon": "#FFE5A8",
        "simbolo": "B",
        "aceleracao": 1.0,
        "velocidade_maxima": 38.0,
        "frase": "O câmbio está em sigilo ultrarrápido.",
    },
}


@dataclass
class Veiculo:
    personagem_id: str
    distancia_m: float = 0.0
    velocidade_ms: float = 0.0
    marcha: int = 1
    tempo_chegada: float | None = None
    nitro_restante: int = 1
    escudos: int = 0
    turbo_nivel: int = 0
    motor_nivel: int = 0
    nitro_ativo_ate: float = 0.0
    penalidade_ate: float = 0.0
    efeitos: list[str] = field(default_factory=list)

    @property
    def definicao(self):
        return PERSONAGENS[self.personagem_id]

    @property
    def nome(self):
        return self.definicao["nome"]

    @property
    def cor(self):
        return self.definicao["cor"]

    @property
    def kmh(self):
        return self.velocidade_ms * 3.6


def outro_personagem(personagem_id: str) -> str:
    if personagem_id not in PERSONAGENS:
        raise ValueError(f"Personagem desconhecido: {personagem_id}")
    return "bolsotron" if personagem_id == "luladroid" else "luladroid"
