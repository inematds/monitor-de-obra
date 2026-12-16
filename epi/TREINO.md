# Roteiro de treino do detector de EPI (próximo passo — NÃO executado)

**Estado:** nada foi baixado, instalado, treinado ou carregado neste repo. Este roteiro é para quando houver aprovação de qual modelo usar, onde treinar e com que dados.

## 1. Decidir antes de começar

| Decisão | Opções | Por quê importa |
|---|---|---|
| Modelo base | detector pequeno pré-treinado (família YOLO nano/small ou equivalente) | Roda em GPU modesta ou CPU a poucos quadros/s |
| Licença | AGPL (Ultralytics) ou alternativa Apache/MIT | Define como o código pode ser distribuído |
| Dataset | público de EPI em construção (conferir licença de cada um) + fotos da sua obra | Modelo treinado só em foto da internet erra na sua luz e no seu ângulo |
| Onde treina | GPU própria ou nuvem | Tempo e custo |

## 2. Dados

1. Classes mínimas: `pessoa`, `capacete`, `cabeca_sem_capacete`. Ensinar a cabeça **sem** capacete é o que deixa o modelo dizer "falta" em vez de só "tem".
2. Formato de rótulo comum: uma linha por caixa, `classe cx cy largura altura`, tudo de 0 a 1.
3. Separar treino / validação / teste. O teste tem de ter fotos que o modelo nunca viu, de preferência da sua obra.

## 3. Treinar

- Partir do modelo pré-treinado, trocar a cabeça para as suas classes, treinar dezenas de épocas em imagens de 640 px.
- Acompanhar o erro caindo e a precisão (mAP) subindo na validação. Parar quando a validação estabilizar.

## 4. Avaliar com honestidade

- Medir por classe. "Sem capacete" costuma ser a classe mais difícil (menos exemplos).
- Testar de noite, contraluz, chuva, gente de costas, gente longe.
- Anotar os números do **seu** teste no README. Número de vídeo da internet não é resultado seu.

## 5. Plugar no kit

Implementar `DetectorEPI.detectar()` em `epi/adaptador.py` devolvendo `PessoaEPI`. A regra de alerta é a mesma do kit: rastreio por id + aviso só depois de N quadros seguidos + cada pessoa contada uma vez.

## 6. Antes de ligar na obra

Aviso aos trabalhadores, sem reconhecimento facial, guardar só o recorte do momento do aviso, prazo de apagamento. Ver `README.md` → Limites.
