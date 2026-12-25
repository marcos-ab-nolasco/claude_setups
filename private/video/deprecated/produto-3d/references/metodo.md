# O método

Quem erra em 3D erra a ordem: põe ouro e luz bonita numa forma torta. A ordem certa é **medida, volume, detalhe, material, luz, movimento**. Cada etapa só começa quando a anterior está aprovada em foto.

## 1. A ficha
No topo de `modelos/nome.py`, antes de qualquer peça:

```python
# FICHA em milímetros
# medido com régua: altura total 226, diâmetro 70
# tirado da foto de frente (72% da altura): ombro começa em 168
# chute: espessura da tampa 3
ALT, R = 226., 35.
ESCALA_RAIO = math.hypot(ALT / 2, R)     # raio da bola que envolve o produto: luz e câmera usam isto
```

**Medir pela foto:** escolha uma medida que a pessoa sabe (a altura) e conte em proporção. Se a tampa ocupa 16% da altura na foto e o produto tem 226 mm, a tampa tem 36 mm. Meça na foto de lado, tirada de longe: de perto, o que está na frente parece maior.

## 2. O volume
Três a sete peças grandes, sem detalhe. Veja em barro, que é a massa cinza que não deixa o material enganar:

```
node 3d.mjs voltas garrafa --barro
```

Sai uma folha com frente, lados, costas, três quartos e de cima, mais as medidas e o total de triângulos. Confira se largura × fundo × altura batem com a ficha.

## 3. A comparação com a foto
```
node 3d.mjs compara garrafa --foto frente.jpg --t 8
```
Sai a foto, o modelo em barro e os dois juntos, com o contorno do modelo em vermelho. `--t` é o segundo do filme em que a câmera está na mesma posição da foto: crie no filme um trecho parado para isso, com `c.cam.olha(...)`, ou um filme só de conferência. Acerte a câmera até a base e o topo baterem; o que sobrar de diferença no meio é erro de forma. Repita para a foto de lado. Duas fotos que batem valem mais que dez ajustes no olho.

## 4. O detalhe
De longe, um cilindro liso já engana. De perto, estas sete coisas separam produto de computação:
1. **Quina quebrada** em tudo (`ch`, `borda` ou o raio dentro de `cantos`): 0,2 a 0,5 mm em metal, 0,8 a 2 em plástico.
2. **Folga entre peças:** 0,2 a 0,4 mm. Peças reais não se fundem; a linha escura entre elas é o que dá leitura.
3. **Espessura:** vidro, tampa e caixa têm parede. Nada é casca.
4. **Pegada:** serrilha, ranhura, costura, textura onde a mão encosta.
5. **Gravação** do tamanho certo. Letra de produto é pequena: 1,5 a 3 mm.
6. **Fixação:** parafuso, encaixe, cola. Alguma coisa segura uma peça na outra.
7. **O avesso:** se a câmera passa por trás, a parte de trás existe.

Olhe o detalhe de perto, uma região por vez, antes de seguir: `node 3d.mjs fotos garrafa --t 1 --largura 900 --colunas 1`.

## 5. Material, luz, movimento
Nesta ordem, cada um no seu manual. Regra de ouro: **mude uma coisa por foto**. Material e luz mexidos juntos, e você não sabe qual estragou.

## Quando a pessoa quer rápido
Caminho de meia hora, que já fica bom: `novo` → trocar o modelo pelo mais parecido do kit → acertar medida, cor e texto → `gira --estudio preto --rapido` para aprovar → `render`. Não pule o barro nem a foto de perto.

<!-- v1.0.0+b1d0ae9862 -->
