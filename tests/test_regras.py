"""Testes com cenas de resposta conhecida. Rodar: .venv/bin/python -m pytest -q"""
import json
from pathlib import Path

import cv2
import numpy as np

from monitor.cli import rodar
from monitor.regras import AreaProibida, ContagemLinha, ParadoNaArea, ponto_no_poligono
from monitor.sintetico import gravar
from monitor.visao import comparar_fotos

QUAD = [(0, 0), (10, 0), (10, 10), (0, 10)]


def test_ponto_no_poligono():
    assert ponto_no_poligono((5, 5), QUAD)
    assert not ponto_no_poligono((15, 5), QUAD)


def test_area_so_dispara_apos_n_quadros_e_uma_vez():
    r = AreaProibida("x", QUAD, n_quadros=3)
    oc = []
    for i in range(10):
        oc += r.quadro(i, {1: (5, 5)})
    assert len(oc) == 1 and oc[0].quadro == 2


def test_area_quadro_isolado_nao_dispara():
    r = AreaProibida("x", QUAD, n_quadros=3)
    oc = []
    for i in range(10):
        oc += r.quadro(i, {1: (5, 5) if i % 2 else (50, 50)})
    assert oc == []


def test_contagem_cada_id_uma_vez_por_sentido():
    c = ContagemLinha((0, 10), (0, 0))  # x>0 = dentro
    oc = []
    xs = [-5, 5, -5, 5, -5]  # vai e volta duas vezes
    for i, x in enumerate(xs):
        oc += c.quadro(i, {7: (x, 5)})
    assert [o.regra for o in oc] == ["entrada", "saida"]


def test_parado():
    r = ParadoNaArea("p", QUAD, n_quadros=5, tolerancia=1)
    oc = []
    for i in range(20):
        oc += r.quadro(i, {3: (5, 5)})
    assert len(oc) == 1


def test_andando_nao_e_parado():
    r = ParadoNaArea("p", [(0, 0), (100, 0), (100, 10), (0, 10)], n_quadros=5, tolerancia=1)
    oc = []
    for i in range(20):
        oc += r.quadro(i, {3: (i * 4, 5)})
    assert oc == []


def test_cena_sintetica_ponta_a_ponta(tmp_path):
    v = gravar(str(tmp_path / "c.mp4"))
    cfg = json.loads((Path(__file__).parent.parent / "config" / "sintetico.json").read_text())
    res = rodar(v, cfg, tmp_path / "s")
    assert res["contagem"] == {"entrada": 3, "saida": 1, "area_proibida": 1, "parado": 1}
    assert (tmp_path / "s" / "relatorio.html").exists()


def test_fotos_diarias():
    a = np.zeros((200, 200, 3), np.uint8)
    b = a.copy()
    cv2.rectangle(b, (0, 0), (99, 99), (255, 255, 255), -1)  # mudou o quarto de cima à esquerda
    r = comparar_fotos(a, b, grade=2)
    assert 0.2 < r["mudou"] < 0.3
    assert r["celulas"][0][0] > 0.9 and r["celulas"][1][1] == 0
