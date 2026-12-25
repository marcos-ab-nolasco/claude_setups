# Qual som para qual imagem

`db` é relativo ao que já está tocando naquele instante: −9 quase não se nota (mas faz falta se tirar), −6 discreto, −3 presente, 0 manda junto, +3 manda sozinho.

| O que acontece na tela | Som | `db` | Detalhe |
|---|---|---|---|
| objeto grande chega e para | `impacto` | −4 a −2 | o pico no quadro em que para, não em que entra |
| objeto pequeno aparece, cartão, etiqueta | `pop` ou `pop_grave` | −9 a −6 | grupo de três: um som só, no primeiro, ou três cada vez mais baixos |
| câmera ou objeto atravessa rápido | `whoosh_curto` | −7 a −5 | o pico quando passa pelo centro; use `pan` de −0,5 a 0,5 no sentido do movimento |
| viagem longa, mergulho, zoom | `whoosh_longo` | −6 a −4 | termine com um `impacto` ou um `pop_grave` na chegada |
| troca de frase, deslize curto | `swish` | −11 a −8 | só nas trocas que importam |
| clarão, foto, luz que estoura | `flash` | −6 a −3 | junto com a batida |
| toque, clique, botão | `clique` | −3 a −1 | é o som que explica o gesto: pode ser claro |
| digitação | `digitar` com `"pico": false` | −10 a −7 | alinhe pelo começo; corte quando o texto termina |
| contagem, números correndo | `tick` em série, depois `ding` no valor final | −12 / −5 | os ticks desaceleram junto com o número |
| acerto, pronto, 100% | `ding` | −6 a −3 | um por vídeo |
| erro, susto, falha de propósito | `glitch` | −6 a −3 | curto; nunca dois |
| expectativa antes do grande momento | `riser` | −9 a −6 | o pico cai **no** momento; corte seco nele |
| o grande momento, a marca | `boom` | −1 a +2 | um por vídeo, com a música abrindo junto |

## O chão do som
Cena com lugar (rua, cozinha, sala) pede um ambiente contínuo e baixo por baixo de tudo, de −30 a −24 dB abaixo da voz: sem ele, os efeitos parecem colados. Os 14 sons do kit não têm ambiente; use uma gravação do lugar ou procure em `~/luz-camera-prompt/bonus-efeitos` (`find ~/luz-camera-prompt/bonus-efeitos -iname '*chuva*'`; o `"som"` da mixagem aceita o caminho do arquivo). Motion abstrato dispensa.

## Empilhar (só onde a cena pede)
- **Chegada pesada:** `whoosh_longo` (pico 0,15 s antes) + `impacto` + `boom` (2 dB abaixo do impacto).
- **Revelação:** `riser` terminando no corte + 0,1 s de silêncio + `boom`.
- **Botão que faz algo grande:** `clique` + `pop_grave` 0,08 s depois.

## Ritmo
- O pico do efeito cai a no máximo 1 quadro do acontecimento. Sons repetidos variam um pouco em volume e velocidade (`vel`).
- Corte visual não precisa de som se a batida da música já cai nele.
- Alinhe no acontecimento, não na batida, quando os dois brigam por menos de 0,08 s: o olho manda.
- Vídeo falado: efeito entre palavras, nunca em cima de consoante forte.

## Sinais de que passou do ponto
Mais de um whoosh a cada quatro segundos; todo texto com som; duas pancadas a menos de 0,3 s; a música parece abaixar e subir sem motivo. Apague o efeito mais fraco e confira de novo.

<!-- ref 29bd9a6841 -->
