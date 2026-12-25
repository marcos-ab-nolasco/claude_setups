# Movimento: o que faz parecer caro

## Sumário
1. A regra
2. Contínuo
3. Curvas e durações
4. Peso e antecipação
5. Cascata
6. Câmera
7. Ritmo
8. Letras
9. Trancos: de onde vêm e como achar
10. Função do tempo

## 1. A regra
Barato é uma fila de aparições: entra, para, some, entra outra. Caro é **uma coisa só, que nunca para e vai virando outra**.
Quem assiste não percebe o efeito; percebe que não deu vontade de sair.

## 2. Contínuo
- **Nada chega a parar.** Comece a próxima mudança quando a anterior ainda tem 20 a 30% do caminho. No `trilho()` as
  mudanças se somam, então a velocidade passa de uma para a outra sem zerar:
  ```js
  const x = trilho([[0, 0], [1.2, 400, .8], [1.7, 120, .9]]);   // em 1,7 s ele ainda ia para 400: faz a curva, não para e volta
  ```
- **Sempre há um segundo movimento, pequeno,** por baixo do principal: a câmera que avança 3%, o disco que segue girando, a
  barra que respira. `deriva(t)` resolve o que ficaria congelado. Discreto: se dá para notar, é demais.
- **Nada entra por fade.** Cada coisa vem de algum lugar: de dentro de outra, da borda do objeto, do ponto que o dedo tocou.
- **Nada sai por fade.** Vira a próxima, é levado por ela, ou sai do quadro com a mesma velocidade com que a cena anda.

## 3. Curvas e durações
| Situação | Curva | Duração |
|---|---|---|
| Objeto chega ou muda de forma | `mola` (padrão do `trilho`), quique 0 a .15 | .6 a .9 s |
| Toque de dedo: aperta e solta | `mola` | .15 s e .5 s, quique .3 na volta |
| Viagem longa, câmera, troca de fundo | `"viaja"` | .9 a 1.4 s |
| Rolagem, giro contínuo, ponteiro | `"reto"`, ou velocidade que cresce | o tempo da frase |
| Zoom | `trilhoLog`: a velocidade parece constante | .9 a 1.6 s |
| Letra | opacidade .2 s, foco .3 s | .014 s entre letras |
| Número que corre | `conta()`: rápido e freia | .8 a 1.2 s |

Quique é tempero: a maioria dos movimentos tem 0. Os que têm, .1 a .2. Mais que .3 só em coisa brincalhona.
Uma passagem inteira entre dois estados leva de .6 a 1.1 s e **começa .1 a .3 s antes da palavra**.

## 4. Peso e antecipação
- Grande anda devagar, pequeno anda depressa. Duas coisas que se movem juntas com a mesma curva parecem coladas: dê a uma
  delas 30 a 60 ms de atraso, ou 10% a mais de duração. Largura e altura também: uma chega um pouco antes da outra.
- Antes de um movimento forte, um recuo pequeno no sentido contrário: o ponto encolhe de 40 para 33 antes de esticar. Dura
  .2 a .3 s e ninguém percebe, só sente.
- O que bate acomoda: passa 2 a 4% do lugar e volta.

## 5. Cascata
Muitos itens nunca se movem todos juntos, nem em fila indiana.
- 40 a 80 itens: 6 a 12 ms entre vizinhos. 3 a 6 itens: 40 a 60 ms. A cascata inteira cabe em .35 s.
- O atraso segue um motivo: a distância até o ponto que o dedo tocou, a ordem em que o ponteiro passa, de baixo para cima
  quando algo enche. `"do primeiro ao último"` é o padrão de todo modelo pronto: evite.

## 6. Câmera
- Está sempre viajando, muito devagar, **com destino**: de 1 a 1.04 ao longo de uma frase. Não balança, não treme.
- Os movimentos grandes são dois ou três por vídeo, e são passagens: mergulhar, recuar, seguir algo.
- A câmera e o objeto não fazem a mesma coisa ao mesmo tempo. Se o objeto cresce, ela recua um pouco.

## 7. Ritmo
- Algo muda a cada 1 ou 2 s. Dentro disso, varie: três passagens rápidas seguidas, depois uma que respira.
- Um momento de quase silêncio antes do ponto mais forte. Pouca coisa na tela, a música abafa, a próxima imagem explode.
- Corte seco: nenhum, ou um só, onde ele significa alguma coisa.
- O fim volta ao começo sempre que der: o último quadro igual ao primeiro faz o vídeo recomeçar sem ninguém notar.

## 8. Letras
- A palavra entra quando é dita: `frase()` já faz isso com os tempos da voz.
- Oito entradas prontas: `foco`, `abre`, `cresce`, `roda`, `onda`, `cai`, `desliza`, `luz`. Escolha pela palavra ("cai" para
  queda, "cresce" para gráfico, "onda" para música). Em frases vizinhas, nunca a mesma.
- Uma entrada nova é só uma função: `ENTRA.sopro = (i, n, v) => ({ x: .6 * Math.exp(-v * 6), a: faz(v - i * .02, 0, .2) })`.
- Quando várias frases repetem o começo ("um botão", "um gráfico", "um relógio"), deixe o começo parado no lugar e troque só
  a palavra nova.

## 9. Trancos: de onde vêm e como achar
`python3 reels.py fluidez <nome>` compara cada quadro com o seguinte. Se apontar tranco, as causas são quase sempre estas:
- **Troca de desenho:** até o instante T quem desenha é a função A, depois é a B, e as duas não coincidem em posição, tamanho
  ou ângulo. Faça B começar com os valores de A naquele quadro.
- **Recorte que começa de outro tamanho:** a forma que toma a tela precisa nascer do tamanho e do ângulo em que está.
- **`if (t > x)` que liga algo já opaco.** Dê a ele um começo: tamanho 0, fora do quadro, ou escondido atrás do objeto.
- **Forma que torce:** dois contornos com começo ou sentido diferentes. Passe o segundo por `casa(A, B)`.
Trecho parado: falta o segundo movimento, ou a próxima mudança começou tarde.

## 10. Função do tempo
O render pula para qualquer quadro. Por isso tudo é conta a partir de `t`: nada de `Math.random()`, `Date`,
`requestAnimationFrame`, transição de CSS ou valor guardado do quadro anterior. Para sorteio, `rnd(i)`; para balanço, `ruido`
e `deriva`. Algo que depende do passado (um giro que muda de velocidade) é somado uma vez, fora do desenho, e guardado numa
tabela: veja `GIRO` no filme de exemplo.

<!-- rev 7d2cb4269d -->
