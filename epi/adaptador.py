"""Adaptador de EPI (capacete, colete, óculos) — PRÓXIMO PASSO, NÃO ATIVO.

O kit atual NÃO detecta capacete. Saber se alguém está sem capacete exige um
modelo de detecção treinado em fotos de EPI. Este arquivo define só o contrato
para plugar um modelo depois, sem mudar as regras:

    detector = MeuDetectorEPI(...)          # você implementa, com o modelo aprovado
    for quadro in video:
        pessoas = detector.detectar(quadro)  # -> list[PessoaEPI]
        objs = {p.id: p.pe for p in pessoas if not p.capacete}
        oc = regra_sem_capacete.quadro(i, objs)   # AreaProibida com polígono = quadro inteiro

A regra "N quadros seguidos, cada pessoa uma vez" já existe em monitor/regras.py
(Persistencia). Roteiro de treino: epi/TREINO.md.

Nada aqui baixa, instala ou carrega modelo.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class PessoaEPI:
    id: int                       # id do rastreio (vem do rastreador do modelo ou de monitor.visao.Rastreador)
    pe: tuple[float, float]       # ponto do pé, em pixels
    capacete: bool
    colete: bool | None = None
    oculos: bool | None = None
    confianca: float = 0.0


class DetectorEPI(Protocol):
    def detectar(self, quadro) -> list[PessoaEPI]: ...


class SemModelo:
    """Implementação nula: deixa explícito que não há detecção de EPI."""

    def detectar(self, quadro) -> list[PessoaEPI]:
        raise RuntimeError("Detecção de EPI precisa de modelo treinado. Veja epi/TREINO.md. O kit não traz nenhum.")
