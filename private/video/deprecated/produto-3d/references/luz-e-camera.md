# Luz e câmera

Em produto, luz é o que aparece **refletido**. Metal, vidro e plástico brilhante mostram o estúdio em volta deles. Por isso se pensa em painéis grandes, nunca em lâmpadas.

## Comece pelo estúdio pronto
```python
c.ch = chao('espelho', 0, c='#030304', rug=.18)
c.L = estudio('preto', R, (0, 0, ALT / 2))         # R = raio da bola que envolve o produto, em mm
for n in ('esq', 'dir', 'frente'): nao_ilumina(c.L[n], c.ch)
```

Os quatro estão em `estudios.jpg`, com os mesmos três produtos.

| Estúdio | Para | Chão | Painéis |
|---|---|---|---|
| `'preto'` | lançamento, metal, vidro, eletrônico | `'espelho'` | `esq` `dir` `topo` `frente` |
| `'branco'` | loja, catálogo, cosmético | `'infinito'` | `esq` `dir` `topo` |
| `'janela'` | móvel, comida, madeira, artesanal | `'infinito'` claro | `sol` `ceu` `dir` |
| `'noite'` | tecnologia, carro, jogo | `'espelho'` | `esq` `dir` `topo` `frente` |

`chao('sombra')` é invisível e só recebe a sombra: use com fundo transparente ou para pôr o produto num vídeo. `ambiente('interior')` reflete um lugar de verdade; aceita arquivo `.hdr` e `.exr`.

## Os cinco gestos de luz
1. **Contorno:** painel fino, um pouco atrás do produto, dos dois lados. É o risco que desenha a silhueta no escuro. Se a peça some no fundo, falta isto.
2. **Varredura:** o mesmo painel andando durante o filme. O brilho corre pela peça e dá vida sem mexer em nada.
   ```python
   aponta(c.L['esq'], (-3.2 * R, kf(t, (0, -160), (2, 80)), 90), (0, 0, ALT / 2))
   ```
3. **Por trás:** painel grande rente às costas. Acende vidro e líquido. Deixe logo atrás do produto, senão o chão tapa.
4. **De cima:** larga e suave, revela a tampa e a forma.
5. **Rosto:** fraca, do lado da câmera. Serve para ler texto. Passou do ponto, achata tudo.

`painel(nome, em, alvo, tam, forca, c, borda)` cria outro. Força de 1 a 3 preenche, 6 a 12 ilumina, 15 a 40 risca contorno. `borda` perto de 1 deixa o reflexo em degradê, que é o que parece caro. `nao_ilumina(luz, peca)` tira uma peça do alcance daquela luz.

**Teste do espelho:** aparece um retângulo branco duro refletido? Suba a `borda`. Uma mancha grande na letra? Tire a luz da frente dela com `nao_ilumina` ou mova.

## Câmera
`c.cam.orbita(alvo, distancia, az, el, lente=85, f=11)`: `az` gira em volta (0 = de frente), `el` é a altura (90 = de cima). `c.cam.olha(de_onde, para_onde)` faz livre. `c.cam.cabe(raio, lente)` devolve a distância para o produto caber inteiro, em pé ou deitado: use sempre, que ele acerta os dois formatos.

- **Lente 85 a 100** para produto. Com 35, ele entorta. Com 55, mostra o conjunto.
- **Foco (`f`)**: macro pede 11 a 16, senão só um fio fica nítido. Produto inteiro, 8 a 11. Sem `f`, tudo nítido.
- **`desloca=(.17, 0)`** leva o produto para a direita sem girar a câmera e abre lugar para o texto.
- **Um movimento só** por plano, com começo e fim macios. `kfz` para distância, `kf` para ângulo.
- **Altura do olho:** objeto pequeno, câmera quase na altura dele (3 a 12 graus) faz parecer grande. De cima (30 a 45) mostra conjunto.

## Vertical e horizontal do mesmo filme
`c.vertical` diz em qual você está. Use para trocar eixo, não para refazer:
```python
q = lambda deitado, em_pe: em_pe if c.vertical else deitado
r = kfz(t, (0, 20), (3, q(60, 46)))
```

<!-- build d1c8e29128 -->
