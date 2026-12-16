"""Cena sintética ROTULADA de canteiro (câmera fixa, vista de cima), com resposta conhecida.

Não é vídeo real: retângulos se movendo sobre um fundo de obra desenhado.
Serve para testar o pipeline inteiro e para a demonstração do vídeo.

Resposta esperada da cena padrão (ver config/sintetico.json):
- 3 entradas pelo portão (ids diferentes) e 1 saída
- 1 ocorrência de área proibida (o objeto que passa sob a área da grua)
- 1 ocorrência de objeto parado na passagem (material largado)
"""
from __future__ import annotations

import cv2
import numpy as np

W, H, FPS = 960, 540, 15


def fundo() -> np.ndarray:
    img = np.full((H, W, 3), (70, 80, 88), np.uint8)
    rng = np.random.default_rng(7)
    img += rng.integers(0, 12, img.shape, dtype=np.uint8)
    cv2.rectangle(img, (40, 40), (300, 250), (110, 110, 110), -1)          # laje
    cv2.rectangle(img, (620, 60), (900, 260), (90, 100, 120), -1)          # galpão
    cv2.line(img, (480, 0), (480, H), (60, 200, 230), 2)                    # marcação do portão
    return img


def _pos(t: int, ini: int, fim: int, a, b):
    if t < ini or t > fim:
        return None
    f = (t - ini) / max(1, fim - ini)
    return (int(a[0] + (b[0] - a[0]) * f), int(a[1] + (b[1] - a[1]) * f))


# (início, fim, de, para, cor) — todos passam pelo portão x=480
TRAJETOS = [
    (10, 70, (420, 420), (560, 420), (40, 200, 255)),     # entra
    (60, 140, (420, 470), (700, 470), (40, 200, 255)),    # entra
    (150, 230, (420, 380), (820, 380), (40, 200, 255)),   # entra e cruza a área da grua (700-860, 330-430)
    (240, 300, (600, 450), (400, 450), (40, 200, 255)),   # sai
]
PARADO = (120, 330, (560, 300))   # material largado na passagem: aparece em 120 e fica


def quadros(n: int = 340):
    base = fundo()
    for t in range(n):
        img = base.copy()
        for ini, fim, a, b, cor in TRAJETOS:
            p = _pos(t, ini, fim, a, b)
            if p:
                cv2.rectangle(img, (p[0] - 14, p[1] - 40), (p[0] + 14, p[1]), cor, -1)
        if PARADO[0] <= t <= PARADO[1]:
            x, y = PARADO[2]
            cv2.rectangle(img, (x - 22, y - 22), (x + 22, y), (30, 120, 200), -1)
        yield img


def gravar(caminho: str, n: int = 340) -> str:
    vw = cv2.VideoWriter(caminho, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for q in quadros(n):
        vw.write(q)
    vw.release()
    return caminho
