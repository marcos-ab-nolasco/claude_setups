# Conferência

## Na folha de quadros (antes de renderizar)
- [ ] O quadro 0 funciona como capa: tem assunto, contraste e não é preto.
- [ ] Dá para entender a história só pela folha, sem som.
- [ ] Nenhuma palavra cortada, encostada na borda ou em cima de rosto.
- [ ] Texto legível com a folha em tamanho de selo.
- [ ] Nas passagens, os quadros do meio são bonitos (tire 8 a 12 entre uma forma e outra).
- [ ] Acentos certos, nomes próprios certos, números reais.
- [ ] Um destaque de cor por quadro.

## No vídeo (`confere.mjs`)
| Aviso | O que fazer |
|---|---|
| congelado em … | dê deriva à pose, ou encurte a cena |
| quadro preto | se não for de propósito, há buraco entre cenas |
| volume fora de -16 a -13 | ajuste `lufs` no arquivo de mixagem |
| some sem fone | dê harmônicos ao grave ou some um toque mais agudo no mesmo instante |
| arquivo grande | `--crf 18` |

## Antes de entregar
- [ ] Assista uma vez inteiro, em velocidade normal, do começo ao fim.
- [ ] O clímax cai na pancada (tire uma foto em `t` da pancada e 0,1 s antes).
- [ ] Nenhum efeito repetido sem motivo.
- [ ] Todo material tem direito de uso.
- [ ] Entregue o vídeo, diga em uma linha o que ele conta e ofereça **um** próximo passo.

## Quando a pessoa pede mudança
Mude só o que ela pediu, refaça a folha daquele trecho e mostre antes e depois. Para renderizar só um pedaço: `render.mjs saida/trecho.mp4 --de 12 --ate 16`.

<!-- ref c8d279f0b9 -->
