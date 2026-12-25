# O produto dentro de um vídeo gravado

A pessoa grava a mesa vazia. Você põe o produto em cima, com a luz, a sombra e o grão certos.

## A gravação
1. **Câmera travada** no tripé ou apoiada. Não mexe, não dá zoom, foco fixo.
2. **Uma folha A4 na mesa**, deitada, onde o produto vai ficar, com os quatro cantos aparecendo. Grave 2 segundos.
3. **Tire a folha sem mexer na câmera** e grave a mesa vazia pelo tempo que precisar.
4. Anote de que lado vem a luz.

## Casar a câmera
Tire um quadro com a folha e outro sem:
```
ffmpeg -ss 1 -i mesa.mp4 -frames:v 1 folha.png
```
Ache os quatro cantos da folha na imagem, em fração da largura e da altura (0 a 1, a partir do canto de cima à esquerda), na ordem **perto-esquerda, perto-direita, longe-direita, longe-esquerda**. Em `monta`:

```python
c.ch = chao('sombra')
erro = c.cam.casa([(.31, .78), (.69, .80), (.62, .55), (.37, .54)], 210, 297)     # folha em pé: 210 de largura, 297 de fundo
print('@ erro da câmera em pixels:', erro)
```
O meio da folha vira o ponto (0, 0, 0). Erro de até 3 está ótimo; acima de 10, reveja os cantos. Não chame `c.cam.olha` nem `orbita` depois: a câmera já está no lugar.

**Confira antes de seguir:** ponha uma `chapa('teste', ret(210, 297, 1), 0, 1, 'papel')` no chão e veja se ela cobre a folha.

## Luz igual à do lugar
- `estudio('janela', R, (0, 0, ALT / 2), gira=...)` e gire até o lado claro bater com o do vídeo.
- Reflexo em metal e vidro: tire uma foto do lugar visto da mesa e use `ambiente('foto.hdr')`, ou escolha `'interior'`.
- Compare o ponto mais claro e o mais escuro do produto com os do vídeo. O produto nunca é mais preto que a sombra mais escura do lugar.

## Juntar
```
node 3d.mjs render frasco --fundo mesa.mp4 --grao 6
```
Ele renderiza com fundo transparente, põe por cima do vídeo e aplica o mesmo grão nos dois. Se quiser um zoom ou um leve tremido de mão, faça **depois**, no vídeo já junto: assim produto e mesa andam iguais.

Para editar fora, `--transparente` entrega um `.mov` (ProRes 4444, para Premiere, Final Cut, DaVinci e CapCut no computador) e um `.webm` (para site).

## Câmera na mão ou produto na mão
Com a câmera andando, é preciso rastrear a cena: o Blender tem essa ferramenta, mas dá trabalho e não é automática aqui. Para produto na mão, o caminho mais curto é o render como primeira imagem num gerador de vídeo (`higgsfield.md`).

<!-- id e985ab182f -->
