# Construction Site Monitor

[![Job site monitor](guia/assets/banner-en.jpg)](https://inematds.github.io/monitor-de-obra/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

The Job Site Monitor is a free kit for people who run a construction site and can't watch it all day. It uses a fixed camera and simple rules to flag who entered a restricted zone, what was left standing in a walkway, how many came in and out through the gate, and where the site changed from one day to the next. It runs on your computer, with no AI model. Hard hats and other PPE are the next step, which needs a trained model.

## 📖 Guide

Full guide: **https://inematds.github.io/monitor-de-obra/guia/en/**

An open kit for using **one fixed camera** on a construction site and receiving alerts based on safety and monitoring rules. It runs **without an AI model**, using only OpenCV and simple rules you can test.

## Current features (tested)

- **Restricted area** — When someone or something enters a polygon (such as a trench or an area under a crane) and stays there for N consecutive frames, the kit issues one alert per object.
- **Gate counting** — Counts entries and exits across a virtual line, counting each object once per direction.
- **Stationary in a passageway** — Flags an object or person that remains still in an area for a minimum time, such as materials left in the way or someone standing still.
- **Daily photo** — Compares two photos taken from the same viewpoint and shows where the site changed in the image.
- **Local report** — `relatorio.html` and `ocorrencias.json` record the time, rule, ID, and a snapshot of each event.

The kit cannot distinguish people from machines or recognize faces. **It cannot detect hard hats or other PPE.** That requires a trained model. See `epi/TREINO.md` for the next step.

See [`OPCOES.md`](OPCOES.md) for more construction site monitoring ideas and what each one requires.

## The process from start to finish

🧠 = session with Nei · ⚙️ = script · 🤖 = `claude -p`

| # | Step | Command / what happens | Who |
|---|---|---|---|
| 1 | Install | `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` | ⚙️ |
| 2 | Test | `.venv/bin/python -m pytest -q` (8 tests using scenes with known outcomes) | ⚙️ |
| 3 | View the demo | `.venv/bin/python -m monitor.cli demo` → `saida/demo/` (annotated video and report) | ⚙️ |
| 4 | Record with your camera | Use a fixed camera to record a clip of the construction site | Person |
| 5 | Draw the rules | Copy `config/sintetico.json` and set the polygon and line coordinates in pixels for your camera image | Person |
| 6 | Run | `.venv/bin/python -m monitor.cli rodar video.mp4 --config minha.json --anotado` | ⚙️ |
| 7 | Fine-tune | Review `anotado.mp4`, increase `n_quadros` if you see false alarms, and adjust `area_min` | Person |
| 8 | Compare daily photos | `.venv/bin/python -m monitor.cli fotos ontem.jpg hoje.jpg` | ⚙️ |
| 9 | Next step (PPE) | Select and approve a model, train it using `epi/TREINO.md`, and integrate it into `epi/adaptador.py` | 🧠 |

## Demo

The demo uses a **labeled synthetic scene** (`monitor/sintetico.py`). Rectangles move across a drawing of a construction site, with six expected events (3 entries, 1 exit, 1 restricted-area event, and 1 stationary-object event). The kit catches all six. Results on real footage depend on the camera, lighting, and settings.

![demo](guia/assets/demo-215.jpg)

## Configuration (`config/*.json`)

| Field | Description |
|---|---|
| `areas_proibidas[]` | `nome`, `poligono` (pixels), `n_quadros` |
| `parado[]` | `nome`, `poligono`, `n_quadros`, `tolerancia` (allowed movement in pixels) |
| `linhas[]` | `nome`, `a`, `b`. Crossing to the right side of the line from a→b counts as an entry |
| `area_min` | Smallest blob (px²) that counts as an object |
| `aprendizado`, `taxa_aprendizado` | Background model memory. With a low learning rate, stationary objects take longer to become part of the background |
| `rotulo` | Fixed text on the annotated video (e.g., "SIMULATION") |

## Limitations (read before using on site)

- **Use as a supplementary tool.** Continue to rely on the occupational safety technician, use PPE, provide training, and comply with Brazil’s Regulatory Standards, especially **NR-18** (occupational health and safety in the construction industry) and **NR-6** (personal protective equipment).
- **Worker identification.** The kit tracks blobs using temporary IDs. It has no facial recognition or other means of identifying individuals.
- **Filming workers.** Images of workers are personal data under Brazil’s General Data Protection Law (LGPD, Law 13,709/2018). Notify workers in writing and post a sign, state the purpose (safety), keep only what you need (the kit saves only a snapshot taken when an alert occurs), and set a deletion deadline (30 days is suggested, except when an incident is under investigation).
- **False alarms and missed alerts can occur.** Lighting, shadows, rain, and camera shake can interfere with detection. Test the kit on footage from your site before relying on it.

## Structure

```
monitor/   regras.py (pure rules) · visao.py (OpenCV) · cli.py · relatorio.py · sintetico.py
epi/       adaptador.py (interface for a future model) · TREINO.md
config/    sintetico.json
tests/     test_regras.py
guia/      guide page in PT/EN/ES
```

**Roadmap** (`OPCOES.md` and step 9) · **Playbook** ([`PLAYBOOK.md`](PLAYBOOK.md)) · **Kit** (this repository).

An educational project by [INEMA.CLUB](https://inema.club). MIT License.