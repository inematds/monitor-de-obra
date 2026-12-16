"""Linha de comando do monitor de obra.

  python -m monitor.cli demo                       # gera a cena sintética e roda tudo
  python -m monitor.cli rodar VIDEO --config X.json [--saida pasta] [--anotado]
  python -m monitor.cli fotos ONTEM.jpg HOJE.jpg [--saida pasta]
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import cv2

from .regras import AreaProibida, ContagemLinha, ParadoNaArea
from .relatorio import escrever_relatorio
from .visao import Detector, Rastreador, comparar_fotos


def montar_regras(cfg: dict):
    regras = []
    for a in cfg.get("areas_proibidas", []):
        regras.append(AreaProibida(a["nome"], [tuple(p) for p in a["poligono"]], a.get("n_quadros", 8)))
    for a in cfg.get("parado", []):
        regras.append(ParadoNaArea(a["nome"], [tuple(p) for p in a["poligono"]], a.get("n_quadros", 60), a.get("tolerancia", 6)))
    for l in cfg.get("linhas", []):
        regras.append(ContagemLinha(tuple(l["a"]), tuple(l["b"]), l.get("nome", "portao")))
    return regras


def desenhar(img, cfg, objs, caixas, alertas):
    for a in cfg.get("areas_proibidas", []):
        pts = [tuple(map(int, p)) for p in a["poligono"]]
        cv2.polylines(img, [__import__("numpy").array(pts)], True, (0, 0, 255), 2)
    for a in cfg.get("parado", []):
        pts = [tuple(map(int, p)) for p in a["poligono"]]
        cv2.polylines(img, [__import__("numpy").array(pts)], True, (0, 200, 255), 1)
    for l in cfg.get("linhas", []):
        cv2.line(img, tuple(map(int, l["a"])), tuple(map(int, l["b"])), (21, 204, 250), 2)
    for (x, y, w, h) in caixas:
        cv2.rectangle(img, (x, y), (x + w, y + h), (255, 255, 255), 1)
    for oid, c in objs.items():
        cv2.putText(img, f"#{oid}", (int(c[0]) + 4, int(c[1]) - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    if cfg.get("rotulo"):
        cv2.putText(img, cfg["rotulo"], (12, img.shape[0] - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    for k, txt in enumerate(alertas[-4:]):
        cv2.putText(img, txt, (12, 26 + 24 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (21, 204, 250), 2)


def rodar(video: str, cfg: dict, saida: Path, anotado: bool = False) -> dict:
    saida.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        raise SystemExit(f"não abriu o vídeo: {video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 15
    det = Detector(cfg.get("area_min", 400), cfg.get("aprendizado", 120), cfg.get("taxa_aprendizado", -1))
    rast = Rastreador(cfg.get("raio", 60))
    regras = montar_regras(cfg)
    ignora = cfg.get("ignorar_primeiros", 20)  # o fundo ainda está aprendendo
    ocorrencias, textos, vw, i = [], [], None, 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        bl = det.blobs(img)
        objs = rast.atualiza([c for c, _ in bl]) if i >= ignora else {}
        for r in regras:
            for o in r.quadro(i, objs):
                ocorrencias.append(o)
                textos.append(f"{i / fps:5.1f}s {o.regra} #{o.objeto} {o.detalhe}")
                if o.regra in ("area_proibida", "parado"):
                    cv2.imwrite(str(saida / f"oc_{len(ocorrencias):03d}_{o.regra}.jpg"), img)
        if anotado:
            if vw is None:
                vw = cv2.VideoWriter(str(saida / "anotado.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps,
                                     (img.shape[1], img.shape[0]))
            desenhar(img, cfg, objs, [b for _, b in bl], textos)
            vw.write(img)
        i += 1
    cap.release()
    if vw:
        vw.release()
    resumo = {"video": video, "quadros": i, "fps": fps, "gerado": time.strftime("%Y-%m-%d %H:%M"),
              "contagem": {}, "ocorrencias": [dict(o.to_dict(), segundo=round(o.quadro / fps, 1)) for o in ocorrencias]}
    for o in ocorrencias:
        resumo["contagem"][o.regra] = resumo["contagem"].get(o.regra, 0) + 1
    (saida / "ocorrencias.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2))
    escrever_relatorio(resumo, saida / "relatorio.html")
    return resumo


def main(argv=None):
    ap = argparse.ArgumentParser(prog="monitor")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demo")
    d.add_argument("--saida", default="saida/demo")
    r = sub.add_parser("rodar")
    r.add_argument("video")
    r.add_argument("--config", required=True)
    r.add_argument("--saida", default="saida/rodada")
    r.add_argument("--anotado", action="store_true")
    f = sub.add_parser("fotos")
    f.add_argument("ontem")
    f.add_argument("hoje")
    f.add_argument("--saida", default="saida/fotos")
    a = ap.parse_args(argv)

    if a.cmd == "demo":
        from .sintetico import gravar
        s = Path(a.saida)
        s.mkdir(parents=True, exist_ok=True)
        v = gravar(str(s / "cena-sintetica.mp4"))
        cfg = json.loads((Path(__file__).parent.parent / "config" / "sintetico.json").read_text())
        res = rodar(v, cfg, s, anotado=True)
        print(json.dumps(res["contagem"], ensure_ascii=False))
    elif a.cmd == "rodar":
        res = rodar(a.video, json.loads(Path(a.config).read_text()), Path(a.saida), a.anotado)
        print(json.dumps(res["contagem"], ensure_ascii=False))
    else:
        s = Path(a.saida)
        s.mkdir(parents=True, exist_ok=True)
        r = comparar_fotos(cv2.imread(a.ontem), cv2.imread(a.hoje))
        cv2.imwrite(str(s / "mudanca.png"), r.pop("mascara"))
        (s / "fotos.json").write_text(json.dumps(r, indent=2))
        print(json.dumps({"mudou": r["mudou"]}))


if __name__ == "__main__":
    main()
