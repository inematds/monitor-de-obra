"""Relatório local em HTML (um arquivo, abre no navegador, nada sai da máquina)."""
from __future__ import annotations

import html
from pathlib import Path

NOMES = {"area_proibida": "Área proibida", "parado": "Parado na passagem", "entrada": "Entradas", "saida": "Saídas"}


def escrever_relatorio(resumo: dict, caminho: Path) -> None:
    cards = "".join(f"<div class=c><b>{v}</b><span>{NOMES.get(k, k)}</span></div>" for k, v in resumo["contagem"].items())
    linhas = "".join(
        f"<tr><td>{o['segundo']}s</td><td>{NOMES.get(o['regra'], o['regra'])}</td><td>#{o['objeto']}</td>"
        f"<td>{html.escape(o['detalhe'])}</td></tr>" for o in resumo["ocorrencias"])
    caminho.write_text(f"""<!doctype html><meta charset=utf-8><title>Monitor de obra</title>
<style>body{{font:16px system-ui;background:#0c0c10;color:#eee;max-width:900px;margin:auto;padding:24px}}
h1{{font-family:Sora,system-ui;color:#FACC15}}.cs{{display:flex;gap:12px;flex-wrap:wrap}}
.c{{background:#1a1a22;padding:14px 18px;border-radius:10px}}.c b{{font-size:32px;color:#FACC15;display:block}}
table{{width:100%;border-collapse:collapse;margin-top:20px}}td{{border-bottom:1px solid #333;padding:6px}}</style>
<h1>Monitor de obra</h1><p>{html.escape(resumo['video'])} · {resumo['quadros']} quadros · gerado {resumo['gerado']}</p>
<div class=cs>{cards}</div><table>{linhas}</table>
<p style="color:#999">Apoio à segurança. Não substitui o técnico de segurança, o EPI nem as normas.</p>""")
