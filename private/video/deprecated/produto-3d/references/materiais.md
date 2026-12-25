# Os materiais

Veja todos em `materiais.jpg`. Pelo nome: `mat='titanio'`. Com ajuste: `mat=anodizado('#20304a', .4)`.

| Família | Nomes do catálogo | Para ajustar |
|---|---|---|
| Metal | `aluminio` `anodizado` `escovado` `titanio` `aco` `aco-polido` `cromo` `ouro` `latao` `cobre` `estanho` `ferro` `lamina` | `metal(cor, aspereza, 'jateado' ou 'escovado' ou 'polido', veio)` |
| Plástico e borracha | `plastico` `brilhante` `fosco` `borracha` `silicone` | `plastico(cor, aspereza, textura)` |
| Pintura | `laca` `tinta-branca` `tinta-preta` | `laca(cor)`, `tinta(cor, brilho)` |
| Vidro e líquido | `vidro` `lente` `fume` `vidro-preto` `agua` | `vidro(cor, aspereza, filme=nm)`, `lente('verde')`, `liquido(cor, mm)` |
| Pele do objeto | `tecido` `forro` `couro` `madeira` `papel` `ceramica` `pedra` | `tecido(cor, fio_mm, 'tela' ou 'sarja')`, `madeira(clara, escura, veio)` |
| Eletrônica e luz | `placa` `chip` `led` | `led(cor, força)`, `tela(imagem, l, a)` |
| A sua arte | | `impresso('arte.png', l, a, metal_=1, verniz=1)`: rótulo de lata, caixa, estampa |

## O que faz parecer de verdade
1. **Aspereza decide tudo.** 0,03 é espelho; 0,2 é metal fino; 0,35 é anodizado; 0,5 é plástico; 0,7 é fosco. Na dúvida, suba: coisa real é mais fosca do que parece.
2. **Cor mais clara do que você pensa.** Preto de produto é cinza bem escuro (`#2c2d31`). Preto puro some no fundo preto e vira buraco. Branco de produto é `#e8e6e1`.
3. **Risco na direção certa.** Peça torneada tem veio `'volta'`; peça reta, `'x'`, `'y'` ou `'z'`.
4. **Vidro precisa de algo atrás.** Sozinho no preto, ele some. Ponha uma luz atrás ou do lado (veja `luz-e-camera.md`).
5. **Dois ou três materiais, não oito.** Um que domina, um que contrasta, um detalhe que brilha.
6. **A escala da textura é física.** Tecido, couro e jateado são medidos em milímetros: se a peça está na medida certa, a textura também está. Se parecer gigante, o modelo é que está pequeno demais.

## Mudar durante o filme
- `acende(material, força)`: liga e apaga led, tela ou gravação. Faça uma cópia antes se outra peça usa o mesmo material: `led('#ffffff').copy()`.
- `troca_tela(peca, 'quadros/0012.png')`: passa um vídeo de interface na tela, quadro a quadro.

## Peça importada com material feio
Arquivo de fora costuma vir com plástico genérico. Troque só o material, mantendo a forma:

```python
p.corpo = importa('modelos/caixa.glb', 180, P)
for o in p.corpo.children_recursive:
    if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(anodizado('#2c2d31'))
```

<!-- rev 142ddcc1bc -->
