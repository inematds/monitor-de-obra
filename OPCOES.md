# O que dá para monitorar numa obra com câmera

Legenda da coluna **Kit hoje**: ✅ funciona neste repo · 🟡 dá para montar com o que já existe aqui (config) · 🔜 precisa de modelo treinado (não incluso) · ✋ fora do escopo do kit.

Dificuldade: 1 (config) a 5 (pesquisa).

| # | Opção | O que resolve | O que precisa | Dif. | Kit hoje |
|---|---|---|---|---|---|
| 1 | **Área proibida** | Alguém entra onde não pode (vala, perímetro de máquina, sob a grua) | Câmera fixa, polígono desenhado, regra de N quadros | 1 | ✅ `areas_proibidas` |
| 2 | **Contagem de entrada e saída** | Quantos passaram pelo portão, em que sentido, a que horas | Câmera fixa sobre o portão, linha virtual | 1 | ✅ `linhas` |
| 3 | **Objeto ou pessoa parado** | Material largado na passagem; alguém parado muito tempo num ponto | Câmera fixa, polígono, tempo mínimo | 2 | ✅ `parado` |
| 4 | **Avanço da obra por foto diária** | Onde a obra mudou de um dia para o outro, por região | Câmera no mesmo lugar e mesma hora, todo dia | 1 | ✅ `monitor fotos` |
| 5 | **Relatório de ocorrências** | Lista com hora, regra, id e foto do momento, sem ninguém assistir horas de vídeo | O próprio kit | 1 | ✅ `relatorio.html` + `ocorrencias.json` |
| 6 | **Pessoa sob carga suspensa** | Gente embaixo do raio da carga da grua | Polígono da área de içamento; para seguir a carga em movimento, modelo | 2 / 4 | 🟡 área fixa · 🔜 área móvel |
| 7 | **Borda sem proteção** | Alguém perto da borda de laje sem guarda-corpo | Polígono na faixa da borda; checar o guarda-corpo exige modelo | 2 / 4 | 🟡 faixa como área proibida |
| 8 | **Proximidade de máquina** | Pessoa perto demais de retroescavadeira, caminhão | Saber o que é máquina e o que é pessoa → modelo | 4 | 🔜 |
| 9 | **Capacete** | Quem está sem capacete | Modelo treinado em fotos de EPI (ver `epi/TREINO.md`), rastreio, regra de N quadros | 3 | 🔜 adaptador em `epi/` |
| 10 | **Colete e óculos** | Mesmo princípio do capacete | Dataset com essas classes; óculos é pequeno e erra mais | 4 | 🔜 |
| 11 | **Queda / pessoa no chão** | Alguém caiu e não levantou | Parado (✅) dá um primeiro aviso; "caído" de verdade pede modelo de pose | 4 | 🟡 parado · 🔜 pose |
| 12 | **Fogo e fumaça** | Início de incêndio no canteiro | Modelo treinado; cor sozinha dá muito falso alarme (sol, solda, colete laranja) | 4 | 🔜 |
| 13 | **Organização do canteiro** | Passagem obstruída, entulho acumulado | Parado (✅) na passagem; "bagunça" geral é subjetivo | 3 | 🟡 |
| 14 | **Entrega de material** | Hora que o caminhão chegou e saiu | Linha no portão de veículos (✅ conta); saber que é caminhão pede modelo ou área_min alta | 2 | 🟡 |
| 15 | **Registro de ocorrências da equipe** | Anotar incidente, quase-acidente, foto | Formulário simples; não é visão computacional | 1 | ✋ (o JSON do kit pode alimentar) |

## Como ler

- **O kit sem modelo sabe que algo se mexe e onde está.** Não sabe se é pessoa, carrinho ou cachorro. Por isso funciona bem com regra de lugar (área, linha, parado) e mal com regra de "o que é".
- **Tudo que pergunta "o que é" ou "está usando o quê" precisa de modelo.** Esse é o próximo passo, e ele exige aprovação, dataset com licença e teste com imagens da sua obra.
- **N quadros seguidos e cada ocorrência uma vez** valem para todas as regras. É o que separa um aviso útil de um alarme que todo mundo aprende a ignorar.

## Limites

Apoio à segurança. Não substitui o técnico de segurança do trabalho, o EPI nem o cumprimento da NR-18 e da NR-6. Veja a seção de limites no `README.md`.
