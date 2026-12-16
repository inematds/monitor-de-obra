# Monitor de obra

[![Monitor de obra](guia/assets/banner-es.jpg)](https://inematds.github.io/monitor-de-obra/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

El Monitor de obra es un kit gratuito para quien dirige una obra y no puede vigilarla todo el día. Usa una cámara fija y reglas simples para avisar quién entró en una zona prohibida, qué quedó parado en el paso, cuántos entraron y salieron por el portón y dónde cambió la obra de un día a otro. Funciona en tu computadora, sin modelo de IA. El casco y otros EPP son el próximo paso, que requiere un modelo entrenado.

## 📖 Guía

Guía completa: **https://inematds.github.io/monitor-de-obra/guia/es/**

Kit abierto para usar **una cámara fija** en la obra y recibir avisos según reglas de seguridad y control, **sin modelo de IA**: solo OpenCV y reglas sencillas que puedes probar.

Funciones actuales (probadas):

- **Zona prohibida**: alguien o algo entra en el polígono (una zanja, la zona bajo la grúa) y permanece allí durante N fotogramas consecutivos → 1 aviso por objeto.
- **Recuento en el acceso**: registra entradas y salidas al cruzar una línea virtual. Cada objeto se cuenta una sola vez por sentido.
- **Inmovilidad en una zona de paso**: detecta un objeto o una persona que permanece inmóvil en una zona durante un tiempo mínimo (material abandonado, alguien detenido).
- **Foto diaria**: compara dos fotos con el mismo encuadre y muestra en qué parte de la imagen ha cambiado la obra.
- **Informe local**: `relatorio.html` + `ocorrencias.json` con la hora, la regla, el ID y una foto del momento.

Lo que **no** hace: no distingue entre personas y máquinas, **no detecta cascos ni otros equipos de protección individual (EPI)** (para ello se necesita un modelo entrenado, como se explica en `epi/TREINO.md`, el siguiente paso) y no reconoce rostros.

Más ideas para la obra y lo que requiere cada una: [`OPCOES.md`](OPCOES.md).

## El proceso, de principio a fin

🧠 = sesión con Nei · ⚙️ = script · 🤖 = `claude -p`

| # | Paso | Comando / qué sucede | Quién |
|---|---|---|---|
| 1 | Instalar | `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` | ⚙️ |
| 2 | Probar | `.venv/bin/python -m pytest -q` (8 pruebas con escenas de resultado conocido) | ⚙️ |
| 3 | Ver la demo | `.venv/bin/python -m monitor.cli demo` → `saida/demo/` (vídeo anotado e informe) | ⚙️ |
| 4 | Grabar con tu cámara | usar una cámara fija para grabar un fragmento de vídeo de la obra | persona |
| 5 | Dibujar las reglas | copiar `config/sintetico.json` y ajustar los polígonos y la línea a las coordenadas en píxeles de tu imagen | persona |
| 6 | Ejecutar | `.venv/bin/python -m monitor.cli rodar video.mp4 --config minha.json --anotado` | ⚙️ |
| 7 | Ajustar | revisar `anotado.mp4`, aumentar `n_quadros` si hay falsas alarmas y ajustar `area_min` | persona |
| 8 | Foto diaria | `.venv/bin/python -m monitor.cli fotos ontem.jpg hoje.jpg` | ⚙️ |
| 9 | Siguiente paso (EPI) | elegir y aprobar un modelo, entrenarlo con `epi/TREINO.md` e integrarlo en `epi/adaptador.py` | 🧠 |

## Demostración

La demo usa una **escena sintética etiquetada** (`monitor/sintetico.py`): rectángulos que se mueven sobre el dibujo de una obra, con un resultado conocido (3 entradas, 1 salida, 1 incursión en una zona prohibida y 1 caso de inmovilidad). El kit detecta correctamente los 6 eventos. En grabaciones reales, los resultados dependen de la cámara, la iluminación y la configuración.

![demo](guia/assets/demo-215.jpg)

## Configuración (`config/*.json`)

| Campo | Qué es |
|---|---|
| `areas_proibidas[]` | `nome`, `poligono` (píxeles), `n_quadros` |
| `parado[]` | `nome`, `poligono`, `n_quadros`, `tolerancia` (desplazamiento permitido en píxeles) |
| `linhas[]` | `nome`, `a`, `b`. Cruzar hacia el lado derecho de a→b cuenta como entrada |
| `area_min` | tamaño mínimo de una mancha (px²) para que cuente como objeto |
| `aprendizado`, `taxa_aprendizado` | memoria del fondo. Con una tasa baja, un objeto inmóvil tarda más en incorporarse al fondo |
| `rotulo` | texto fijo en el vídeo anotado (p. ej., «SIMULACIÓN») |

## Límites (lee esto antes de usarlo en la obra)

- **Herramienta de apoyo.** No sustituye al técnico de seguridad laboral, a los EPI, a la formación ni al cumplimiento de las Normas Reglamentarias brasileñas, en especial la **NR-18** (seguridad y salud en el trabajo en la industria de la construcción) y la **NR-6** (equipos de protección individual).
- **Sin reconocimiento facial.** El kit trabaja con manchas e identificadores temporales y no identifica a las personas.
- **Personas grabadas.** La imagen de un trabajador es un dato personal (LGPD, Ley 13.709/2018). Informa a los trabajadores por escrito y mediante un cartel, indica la finalidad (seguridad), conserva solo lo necesario (el kit guarda únicamente una foto del momento del aviso) y fija un plazo de eliminación (se sugieren 30 días, salvo que haya un incidente en investigación).
- **Puede haber falsas alarmas y eventos sin aviso.** La luz, las sombras, la lluvia y las vibraciones de la cámara afectan a la detección. Haz pruebas con vídeos de tu obra antes de confiar en el sistema.

## Estructura

```
monitor/   regras.py (reglas puras) · visao.py (OpenCV) · cli.py · relatorio.py · sintetico.py
epi/       adaptador.py (contrato para un modelo futuro) · TREINO.md
config/    sintetico.json
tests/     test_regras.py
guia/      página en PT/EN/ES
```

Tres perspectivas: **Roadmap** (`OPCOES.md` + paso 9) · **Playbook** ([`PLAYBOOK.md`](PLAYBOOK.md)) · **Kit** (este repositorio).

Proyecto educativo de [INEMA.CLUB](https://inema.club). Licencia MIT.