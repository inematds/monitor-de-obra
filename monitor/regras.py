"""Regras puras do monitor de obra (sem OpenCV, sem modelo).

Tudo aqui recebe dados simples (ids, pontos, booleanos por quadro) e devolve
ocorrências. Por isso dá para testar com cenas sintéticas de resposta conhecida.

Princípios:
- Um alarme só dispara depois de N quadros seguidos com a condição (evita
  falso alarme de um quadro ruim).
- Cada ocorrência é contada UMA vez por objeto rastreado (id) e por regra.
"""
from __future__ import annotations

from dataclasses import dataclass, field


Ponto = tuple[float, float]


def ponto_no_poligono(p: Ponto, poligono: list[Ponto]) -> bool:
    """Ray casting. Borda conta como dentro só por acaso numérico; use áreas com folga."""
    x, y = p
    dentro = False
    n = len(poligono)
    for i in range(n):
        x1, y1 = poligono[i]
        x2, y2 = poligono[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                dentro = not dentro
    return dentro


def lado_da_linha(p: Ponto, a: Ponto, b: Ponto) -> int:
    """+1 de um lado, -1 do outro, 0 em cima da linha."""
    v = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    return (v > 0) - (v < 0)


@dataclass
class Ocorrencia:
    regra: str
    objeto: int
    quadro: int
    detalhe: str = ""

    def to_dict(self) -> dict:
        return {"regra": self.regra, "objeto": self.objeto, "quadro": self.quadro, "detalhe": self.detalhe}


@dataclass
class Persistencia:
    """Conta quadros seguidos por id; dispara uma vez quando chega a N."""
    n: int
    seguidos: dict[int, int] = field(default_factory=dict)
    disparados: set[int] = field(default_factory=set)

    def atualiza(self, oid: int, condicao: bool) -> bool:
        if not condicao:
            self.seguidos[oid] = 0
            return False
        self.seguidos[oid] = self.seguidos.get(oid, 0) + 1
        if self.seguidos[oid] >= self.n and oid not in self.disparados:
            self.disparados.add(oid)
            return True
        return False


class AreaProibida:
    """Objeto dentro do polígono por N quadros seguidos -> 1 ocorrência por id."""

    def __init__(self, nome: str, poligono: list[Ponto], n_quadros: int = 8):
        self.nome, self.poligono = nome, poligono
        self.p = Persistencia(n_quadros)

    def quadro(self, i: int, objetos: dict[int, Ponto]) -> list[Ocorrencia]:
        out = []
        for oid in set(self.p.seguidos) - set(objetos):
            self.p.seguidos[oid] = 0  # sumiu do quadro: zera a sequência
        for oid, c in objetos.items():
            if self.p.atualiza(oid, ponto_no_poligono(c, self.poligono)):
                out.append(Ocorrencia("area_proibida", oid, i, self.nome))
        return out


class ParadoNaArea:
    """Objeto quase imóvel (anda menos que `tolerancia` px) dentro da área por N quadros.

    Serve para material largado em passagem ou pessoa parada/caída num ponto.
    """

    def __init__(self, nome: str, poligono: list[Ponto], n_quadros: int = 60, tolerancia: float = 6.0):
        self.nome, self.poligono, self.tol = nome, poligono, tolerancia
        self.p = Persistencia(n_quadros)
        self.ancora: dict[int, Ponto] = {}

    def quadro(self, i: int, objetos: dict[int, Ponto]) -> list[Ocorrencia]:
        out = []
        for oid, c in objetos.items():
            a = self.ancora.get(oid)
            parado = a is not None and abs(c[0] - a[0]) <= self.tol and abs(c[1] - a[1]) <= self.tol
            if a is None or not parado:
                self.ancora[oid] = c
            cond = parado and ponto_no_poligono(c, self.poligono)
            if self.p.atualiza(oid, cond):
                out.append(Ocorrencia("parado", oid, i, self.nome))
        return out


class ContagemLinha:
    """Conta travessias de uma linha (entrada/saída). Cada id conta uma vez por sentido."""

    def __init__(self, a: Ponto, b: Ponto, nome: str = "portao"):
        self.a, self.b, self.nome = a, b, nome
        self.ultimo_lado: dict[int, int] = {}
        self.entradas: set[int] = set()
        self.saidas: set[int] = set()

    def quadro(self, i: int, objetos: dict[int, Ponto]) -> list[Ocorrencia]:
        out = []
        for oid, c in objetos.items():
            lado = lado_da_linha(c, self.a, self.b)
            if lado == 0:
                continue
            antes = self.ultimo_lado.get(oid)
            self.ultimo_lado[oid] = lado
            if antes is None or antes == lado:
                continue
            if lado > 0 and oid not in self.entradas:
                self.entradas.add(oid)
                out.append(Ocorrencia("entrada", oid, i, self.nome))
            elif lado < 0 and oid not in self.saidas:
                self.saidas.add(oid)
                out.append(Ocorrencia("saida", oid, i, self.nome))
        return out
