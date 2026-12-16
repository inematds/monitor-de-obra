# Playbook: monitor de obra, da pasta vazia ao kit funcionando

## Árvore final

```
monitor-de-obra/
├── monitor/{__init__,regras,visao,cli,relatorio,sintetico}.py
├── epi/{adaptador.py,TREINO.md}
├── config/sintetico.json
├── tests/test_regras.py
├── requirements.txt
└── README.md · OPCOES.md · PLAYBOOK.md
```

## Passo 1 — ambiente
```bash
mkdir monitor-de-obra && cd monitor-de-obra && git init
python3 -m venv .venv && .venv/bin/pip install opencv-python-headless numpy pytest
```

## Passo 2 — regras puras primeiro (`monitor/regras.py`)
Sem OpenCV. Funções e classes que recebem `{id: (x, y)}` por quadro e devolvem ocorrências:
- `ponto_no_poligono` (ray casting) e `lado_da_linha` (sinal do produto vetorial).
- `Persistencia(n)`: conta quadros seguidos por id; dispara **uma vez** ao chegar a N; zera quando a condição falha.
- `AreaProibida`, `ParadoNaArea` (âncora + tolerância em px), `ContagemLinha` (troca de lado = travessia; um id conta uma vez por sentido).

**Prompt para Claude Code/Codex:** "Escreva regras puras em Python para câmera fixa: área proibida por polígono com N quadros seguidos, contagem por linha (entrada/saída, cada id uma vez por sentido) e objeto parado em área; sem dependências; com testes pytest de resposta conhecida."

## Passo 3 — testes antes da visão (`tests/test_regras.py`)
Casos: dispara só após N quadros; quadro isolado não dispara; vai-e-volta conta 1 entrada e 1 saída; andando não é parado.

## Passo 4 — visão (`monitor/visao.py`)
- `Detector`: `createBackgroundSubtractorMOG2` → abertura + dilatação → contornos → caixas acima de `area_min`. Ponto do objeto = **pé** (base da caixa), que é o que pisa na área.
- `taxa_aprendizado` baixa depois do aquecimento: sem isso, objeto parado vira fundo em ~2 s e a regra "parado" nunca dispara (achado no teste).
- `Rastreador`: id do centro mais próximo dentro de `raio`; some após K quadros sem ver.
- `comparar_fotos`: diferença em cinza borrado, fração alterada total e por célula.

## Passo 5 — cena sintética com gabarito (`monitor/sintetico.py`)
Fundo desenhado + 4 trajetos + 1 objeto largado. Gabarito: 3 entradas, 1 saída, 1 área proibida, 1 parado. Teste ponta a ponta compara a contagem exata.

## Passo 6 — CLI e relatório
`demo`, `rodar`, `fotos`. Grava `ocorrencias.json`, `relatorio.html` (tema preto/amarelo) e foto de cada aviso.

```bash
.venv/bin/python -m pytest -q          # 8 passed
.venv/bin/python -m monitor.cli demo   # {"entrada": 3, "parado": 1, "area_proibida": 1, "saida": 1}
```

## Passo 7 — EPI (só contrato)
`epi/adaptador.py` define `PessoaEPI` e `DetectorEPI`; `SemModelo` falha de propósito. O treino fica documentado em `epi/TREINO.md` e só roda com modelo aprovado.

## Passo 8 — levar para a obra
Câmera fixa e firme · gravar 10 min · desenhar polígonos nos pixels reais · rodar com `--anotado` · ajustar `n_quadros`/`area_min` até o falso alarme sumir · avisar os trabalhadores (README → Limites).

## Agendamento (opcional)
Rodar o relatório do dia por cron sobre o arquivo gravado pela câmera:
```
0 19 * * * cd ~/monitor-de-obra && .venv/bin/python -m monitor.cli rodar /gravacoes/hoje.mp4 --config obra.json --saida saida/$(date +\%F)
```
