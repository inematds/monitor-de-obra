# Monitor de obra

[![Monitor de obra](guia/assets/banner.jpg)](https://inematds.github.io/monitor-de-obra/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

O Monitor de obra é um kit grátis para quem toca uma obra e não consegue olhar o canteiro o dia inteiro. Ele usa uma câmera fixa e regras simples para avisar quem entrou em área proibida, o que ficou parado na passagem, quantos entraram e saíram pelo portão e onde a obra mudou de um dia para o outro. Roda no seu computador, sem modelo de IA. Capacete e outros EPIs ficam para o próximo passo, que precisa de modelo treinado.

## 📖 Guia de uso

Guia completo: **https://inematds.github.io/monitor-de-obra/guia/**

Kit aberto para usar **uma câmera fixa** no canteiro de obra e receber avisos de regras de segurança e controle, **sem modelo de IA**: só OpenCV e regras simples que você testa.

O que ele faz hoje (testado):

- **Área proibida**: alguém ou algo entrou no polígono (vala, área sob a grua) e ficou lá N quadros seguidos → 1 aviso por objeto.
- **Contagem no portão**: entradas e saídas por uma linha virtual, cada objeto contado uma vez por sentido.
- **Parado na passagem**: objeto ou pessoa imóvel numa área por tempo mínimo (material largado, alguém parado).
- **Foto diária**: compara duas fotos do mesmo enquadramento e mostra em que parte da imagem a obra mudou.
- **Relatório local**: `relatorio.html` + `ocorrencias.json` com hora, regra, id e foto do momento.

O que ele **não** faz: não sabe se é pessoa ou máquina, **não detecta capacete nem outro EPI** (isso precisa de modelo treinado: ver `epi/TREINO.md`, próximo passo), não reconhece rostos.

Mais ideias para a obra e o que cada uma exige: [`OPCOES.md`](OPCOES.md).

## O processo, do início ao fim

🧠 = sessão com o Nei · ⚙️ = script · 🤖 = `claude -p`

| # | Passo | Comando / o que acontece | Quem |
|---|---|---|---|
| 1 | Instalar | `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt` | ⚙️ |
| 2 | Testar | `.venv/bin/python -m pytest -q` (8 testes com cenas de resposta conhecida) | ⚙️ |
| 3 | Ver a demo | `.venv/bin/python -m monitor.cli demo` → `saida/demo/` (vídeo anotado, relatório) | ⚙️ |
| 4 | Gravar a sua câmera | câmera fixa, um trecho de vídeo do canteiro | pessoa |
| 5 | Desenhar as regras | copiar `config/sintetico.json`, trocar polígonos e linha para os pixels da sua imagem | pessoa |
| 6 | Rodar | `.venv/bin/python -m monitor.cli rodar video.mp4 --config minha.json --anotado` | ⚙️ |
| 7 | Ajustar | ver `anotado.mp4`; subir `n_quadros` se houver falso alarme, ajustar `area_min` | pessoa |
| 8 | Foto diária | `.venv/bin/python -m monitor.cli fotos ontem.jpg hoje.jpg` | ⚙️ |
| 9 | Próximo passo (EPI) | escolher e aprovar modelo, treinar com `epi/TREINO.md`, plugar em `epi/adaptador.py` | 🧠 |

## Demonstração

A demo usa uma **cena sintética rotulada** (`monitor/sintetico.py`): retângulos se movendo sobre um canteiro desenhado, com resposta conhecida (3 entradas, 1 saída, 1 área proibida, 1 parado). O kit acerta os 6. Não é vídeo real; em vídeo real os números dependem da câmera, da luz e do ajuste.

![demo](guia/assets/demo-215.jpg)

## Configuração (`config/*.json`)

| Campo | O que é |
|---|---|
| `areas_proibidas[]` | `nome`, `poligono` (pixels), `n_quadros` |
| `parado[]` | `nome`, `poligono`, `n_quadros`, `tolerancia` (px que pode mexer) |
| `linhas[]` | `nome`, `a`, `b`. Atravessar para o lado direito de a→b = entrada |
| `area_min` | menor mancha (px²) que conta como objeto |
| `aprendizado`, `taxa_aprendizado` | memória do fundo; taxa baixa = objeto parado demora a virar fundo |
| `rotulo` | texto fixo no vídeo anotado (ex.: "SIMULAÇÃO") |

## Limites (leia antes de ligar na obra)

- **Apoio, não substituto.** Não substitui o técnico de segurança do trabalho, o EPI, o treinamento nem o cumprimento das Normas Regulamentadoras, em especial a **NR-18** (segurança e saúde no trabalho na indústria da construção) e a **NR-6** (equipamento de proteção individual).
- **Sem reconhecimento facial.** O kit trabalha com manchas e ids temporários; não identifica quem é a pessoa.
- **Pessoas filmadas.** Imagem de trabalhador é dado pessoal (LGPD, Lei 13.709/2018): avisar os trabalhadores por escrito e com placa, dizer a finalidade (segurança), guardar só o necessário (o kit grava só a foto do momento do aviso) e definir prazo de apagamento (sugestão: 30 dias, salvo ocorrência em apuração).
- **Falso alarme e alarme perdido acontecem.** Luz, sombra, chuva e câmera tremendo atrapalham. Teste com vídeo da sua obra antes de confiar.

## Estrutura

```
monitor/   regras.py (regras puras) · visao.py (OpenCV) · cli.py · relatorio.py · sintetico.py
epi/       adaptador.py (contrato para modelo futuro) · TREINO.md
config/    sintetico.json
tests/     test_regras.py
guia/      página PT/EN/ES
```

Três visões: **Roadmap** (`OPCOES.md` + passo 9) · **Playbook** ([`PLAYBOOK.md`](PLAYBOOK.md)) · **Kit** (este repo).

Projeto educacional do [INEMA.CLUB](https://inema.club). Licença MIT.
