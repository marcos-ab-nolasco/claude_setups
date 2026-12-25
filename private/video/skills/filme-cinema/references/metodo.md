# Método: da ideia ao filme

## 1. A história em uma respiração
Todo filme curto que funciona cabe nisto: **alguém quer algo → algo impede → algo muda → e agora?** Escreva as quatro partes em quatro linhas antes de pensar em efeito. Se uma delas faltar, pergunte à pessoa; não invente.

Para quem não tem história, só um lançamento: **isto não existia → é assim que funciona → veja o tamanho disso → é seu.**

## 2. Quanto tempo
| Para | Duração | Cenas |
|---|---|---|
| abertura, teaser | 8 a 15 s | 2 a 4 |
| filme de marca, lançamento | 20 a 35 s | 5 a 8 |
| história narrada | 45 a 90 s | 10 a 18 |

Uma cena respira entre 1,5 e 4 s. Menos que isso só em rajada com motivo; mais que isso só se algo grande estiver acontecendo.

## 3. O mapa
Comece pela música: `batidas.mjs` dá o `bpm` e a `batida0`. Um compasso (4 batidas) é a unidade de cena. Ponha as trocas no início do compasso e o clímax na maior pancada.

| s | ouve | vê | vira a próxima |
|---|---|---|---|
| 0–3 | silêncio, teclado | o pedido sendo digitado | o texto se desfaz em pontos |
| 3–7 | o grave entra | os pontos montam o objeto | o objeto explode no número |
| … | | | |

A quarta coluna é a mais importante: **cada cena termina virando a seguinte.** Se a resposta for "corta", pense de novo; corte seco é recurso raro e cai sempre na batida.

## 4. Direção: o que faz parecer caro
1. **Um motivo só.** O mesmo elemento do começo ao fim, sempre se transformando.
2. **Uma ideia grande por vez.** Nos momentos importantes, plano contínuo, câmera quase parada e uma coisa enorme acontecendo. Sequência de clipes com zoom borrado e um "whoosh" por corte parece amador justamente quando devia impressionar.
3. **O número cresce junto com a coisa.** Não ponha contador ao lado de desenho: faça a quantidade encher o quadro.
4. **A prova vira o próximo mundo.** A multidão de pontos que provou o número se junta e vira o produto.
5. **Pouca cor.** Fundo quase preto (nunca `#000` chapado em tudo), texto quase branco, um destaque.
6. **Escala.** Alterne o muito pequeno com o muito grande. Um texto pequeno num quadro vazio pesa mais que um texto gigante.
7. **Gráfico com altos e baixos.** Linha reta subindo não convence ninguém.
8. **Silêncio é pancada.** Um segundo quase sem som antes do clímax vale mais que dois efeitos. Chegue nele aos poucos (volume e agudo fechando por 2 a 3 s), nunca de repente.
9. **Nada complicado em cima de frase rápida.** Se a narração corre, a imagem simplifica.

## 5. Movimento
- **Chegar:** rápido no começo e pouso longo (`Z.o3`, `Z.expo`). Metade do caminho no primeiro quarto do tempo.
- **Viajar** de um mundo a outro: `Z.io2` ou `Z.io3`, com o pico de velocidade no meio.
- **Acompanhar** algo: linear.
- **Depois de chegar, derive:** 1 a 5% de escala por segundo, ou alguns px.
- **Rápido pede subquadro:** `N: 20` a `28` nas passagens. É motion blur de verdade; sem ele, velocidade vira tremedeira.
- **Câmera não treme na batida.** A batida se sente no que entra, acende ou se transforma.

## 6. Texto na tela
- Legenda: uma ou duas palavras por vez, no centro, peso 500, por volta de 92 px num quadro de 1080. Mais fino que isso some no celular.
- **Vai pôr um título por cima, no aplicativo?** Deixe os primeiros segundos sem legenda e o topo livre para ele.
- Área segura em 9:16: x de 90 a 940, y de 250 a 1500 (num quadro de 1080 por 1920).
- Uma palavra em destaque por frase, no máximo.
- Fale com quem assiste: "você". Use "eu" só quando a história é da pessoa.

## 7. Dois formatos
9:16 e 16:9 são dois enquadramentos, não um corte. Multiplique tamanhos por `UN`, posicione por `MX`, `MY`, `W` e `H` e confira os dois com `fotos.mjs`. No quadro em pé, quebre a frase em duas linhas e use a altura; no deitado, deixe respirar dos lados.

<!-- rev 6e1231d3e9 -->
