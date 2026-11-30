"""Apoio dos testes: backend de som falso (não toca nada de verdade)."""


class FakeBackend:
    def __init__(self, falhar=False):
        self.tocados = []
        self.paradas = 0
        self.falhar = falhar

    def tocar(self, arquivo):
        if self.falhar:
            raise OSError("sem placa de som")
        self.tocados.append(arquivo)
        return True

    def parar(self):
        self.paradas += 1
