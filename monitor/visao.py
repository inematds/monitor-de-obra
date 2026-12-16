"""Parte de visão: câmera fixa -> objetos em movimento com id (sem modelo de IA).

Usa subtração de fundo (MOG2 do OpenCV) e um rastreador de centróides simples.
Não sabe O QUE é o objeto (pessoa, carrinho, caminhão): só que algo se mexe ali.
Para saber "é uma pessoa sem capacete" é preciso modelo; veja epi/adaptador.py.
"""
from __future__ import annotations

import math

import cv2
import numpy as np


class Rastreador:
    """Associa cada blob ao id mais próximo do quadro anterior (distância máxima `raio`)."""

    def __init__(self, raio: float = 60.0, some_apos: int = 15):
        self.raio, self.some_apos = raio, some_apos
        self.prox_id = 1
        self.objs: dict[int, tuple[float, float]] = {}
        self.sumido: dict[int, int] = {}

    def atualiza(self, centros: list[tuple[float, float]]) -> dict[int, tuple[float, float]]:
        livres = dict(self.objs)
        visto: dict[int, tuple[float, float]] = {}
        for c in centros:
            melhor, dmin = None, self.raio
            for oid, p in livres.items():
                d = math.dist(c, p)
                if d < dmin:
                    melhor, dmin = oid, d
            if melhor is None:
                melhor = self.prox_id
                self.prox_id += 1
            else:
                livres.pop(melhor)
            visto[melhor] = c
        for oid in livres:
            self.sumido[oid] = self.sumido.get(oid, 0) + 1
        for oid in [o for o, k in self.sumido.items() if k > self.some_apos]:
            self.objs.pop(oid, None)
            self.sumido.pop(oid, None)
        for oid, c in visto.items():
            self.objs[oid] = c
            self.sumido.pop(oid, None)
        return visto


class Detector:
    def __init__(self, area_min: int = 400, aprendizado: int = 120, taxa: float = -1):
        self.fundo = cv2.createBackgroundSubtractorMOG2(history=aprendizado, varThreshold=32, detectShadows=False)
        self.area_min = area_min
        self.taxa = taxa  # -1 = automático; baixo (ex. 0.0005) = objeto parado demora a virar fundo
        self.n = 0
        self.k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    def blobs(self, quadro: np.ndarray) -> list[tuple[tuple[float, float], tuple[int, int, int, int]]]:
        self.n += 1
        m = self.fundo.apply(quadro, learningRate=-1 if self.n < 30 else self.taxa)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, self.k)
        m = cv2.dilate(m, self.k, iterations=2)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        out = []
        for c in cs:
            if cv2.contourArea(c) < self.area_min:
                continue
            x, y, w, h = cv2.boundingRect(c)
            out.append(((x + w / 2, y + h), (x, y, w, h)))  # centro = pé do objeto
        return out


def comparar_fotos(a: np.ndarray, b: np.ndarray, limiar: int = 40, grade: int = 4) -> dict:
    """Foto diária: quanto da imagem mudou entre dois dias (mesma câmera, mesmo enquadramento).

    Devolve a fração total alterada e a fração por célula de uma grade `grade x grade`,
    para o relatório apontar ONDE a obra mudou. Não diz o que foi construído.
    """
    ga = cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (7, 7), 0)
    gb = cv2.GaussianBlur(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), (7, 7), 0)
    gb = cv2.resize(gb, (ga.shape[1], ga.shape[0]))
    d = (cv2.absdiff(ga, gb) > limiar).astype(np.uint8)
    h, w = d.shape
    celulas = [[round(float(d[r * h // grade:(r + 1) * h // grade, c * w // grade:(c + 1) * w // grade].mean()), 3)
                for c in range(grade)] for r in range(grade)]
    return {"mudou": round(float(d.mean()), 3), "celulas": celulas, "mascara": d * 255}
