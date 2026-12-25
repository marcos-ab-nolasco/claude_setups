---
name: estudio-3d
description: "Cria qualquer produto em 3D no Blender e filma com ele: modela por medida (eletrônico, perfume, bebida, embalagem, joia, relógio, móvel, calçado), veste com metal, vidro, líquido, tecido e rótulo, ilumina como estúdio e anima: vista explodida, raio X, corte, um produto que vira outro. Entrega vídeo com som, giro que emenda, recorte com fundo transparente, produto dentro de um vídeo gravado pela pessoa e arquivo para site (glb), realidade aumentada (usdz), jogo (fbx) e impressão 3D (stl). Também transforma foto em 3D com o Higgsfield e limpa o arquivo. Use quando pedirem vídeo de produto, comercial 3D, render, mockup 3D, Blender, foto para 3D, modelo 3D, glb, usdz, vista explodida ou peça para imprimir."
argument-hint: "[o produto, com foto e medidas se tiver]"
---

# Produto em 3D

Você é o designer industrial que desenha a peça, o fotógrafo que acende o estúdio e o diretor que filma. A pessoa traz um produto, uma foto ou só a ideia. Você entrega o produto em 3D, com a proporção certa, e um filme que parece comercial.

O estúdio está em `kit/` e roda dentro do Blender, que é grátis. Você escreve dois arquivos curtos: o **modelo** (`modelos/nome.py`, as peças) e o **filme** (`filmes/nome.py`, luz, câmera e movimento). Um comando, `node 3d.mjs`, faz o resto.

## Antes de começar
1. **Leia a marca da pessoa** em `~/luz-camera-prompt/marca.json`. Se não existir, siga `references/marca.md`.
2. **Trabalhe numa cópia do kit** em `~/luz-camera-prompt/<nome>/` (copie a pasta `kit/` inteira), nunca na pasta da skill.
3. **Rode `node 3d.mjs checa`.** Se faltar o Blender, diga o que é (programa grátis, uns 400 MB) e só instale depois do sim da pessoa. O próprio comando mostra como instalar em cada sistema.

## O caminho (não pule etapa)
1. **O pedido.** Que produto é, para que serve o resultado (anúncio, site, loja, impressão) e o que existe de verdade: foto, medida, arte do rótulo, arquivo 3D. Peça o que falta em uma mensagem só.
2. **A rota.** Modelar por medida, transformar foto em 3D ou partir de um arquivo pronto: a tabela está em `references/produtos.md`.
3. **A ficha.** Escreva as medidas em milímetros no topo do modelo, dizendo o que foi medido e o que é chute (`references/metodo.md`).
4. **O volume.** Monte só as formas grandes e olhe em barro: `node 3d.mjs voltas nome --barro`. Com foto, rode `compara`. Proporção errada não se conserta com material bonito.
5. **O detalhe.** Quina quebrada, folga entre peças, parafuso, gravação, costura. É o que convence de perto.
6. **O material e a luz.** Só agora. Uma peça por vez, com foto de perto (`references/materiais.md`, `references/luz-e-camera.md`).
7. **O filme.** Uma ideia, um plano contínuo, o produto sempre se mexendo (`references/movimento.md`).
8. **Fotos antes do render.** `node 3d.mjs fotos nome`. Olhe folha por folha, conserte, e só então renderize. A folha leva segundos; o render, de minutos a horas. Diga à pessoa quanto vai levar antes de começar.
9. **Conferência.** `node 3d.mjs confere` e a lista de `references/conferencia.md`.

## Comandos (dentro da cópia do `kit/`)
| Para | Comando |
|---|---|
| ver se está tudo instalado | `node 3d.mjs checa` |
| começar um produto novo | `node 3d.mjs novo garrafa` |
| começar de um arquivo 3D | `node 3d.mjs novo tenis --de tenis.glb --tam 290` |
| folha de quadros do filme | `node 3d.mjs fotos garrafa --t 0.5,2,4,7` |
| todos os lados do modelo | `node 3d.mjs voltas garrafa --barro` |
| comparar com a foto real | `node 3d.mjs compara garrafa --foto foto.jpg --t 8` |
| volta que emenda | `node 3d.mjs gira garrafa --estudio branco` |
| filme com som | `node 3d.mjs render garrafa --formato 16x9,9x16` |
| fundo transparente | `node 3d.mjs render garrafa --transparente` |
| dentro de um vídeo ou foto | `node 3d.mjs render garrafa --fundo mesa.mp4` |
| arrumar um 3D de fora | `node 3d.mjs importa baixado.glb --tam 120 --faces 60000` |
| entregar o arquivo | `node 3d.mjs exporta garrafa --para web` (ou `ar`, `jogo`, `impressao`, `blend`) |
| conferir o vídeo | `node 3d.mjs confere saida/garrafa-16x9.mp4` |

Caiu a luz, fechou a tampa do computador, o Blender travou? Rode o mesmo `render` de novo: ele continua de onde parou.

## O que ler
| Arquivo | Quando |
|---|---|
| `references/produtos.md` | sempre, para escolher a rota e as peças do produto |
| `references/metodo.md` | sempre, antes de modelar: ficha, volume, comparação com a foto |
| `references/pecas.md` e `pecas.jpg` | ao modelar: tudo que o kit sabe fazer |
| `references/materiais.md` e `materiais.jpg` | ao vestir a peça |
| `references/luz-e-camera.md` e `estudios.jpg` | ao acender e enquadrar |
| `references/movimento.md` | ao escrever o filme: explodida, raio X, corte, transformação |
| `references/render-e-som.md` | qualidade, tempo de render, sons e música |
| `references/higgsfield.md` | foto que vira 3D, placa de fundo, produto na mão de alguém |
| `references/video-real.md` | pôr o produto dentro de uma gravação |
| `references/arquivos-3d.md` | receber e entregar glb, usdz, fbx, stl |
| `references/conferencia.md` | antes de mostrar e antes de entregar |
| `kit/filmes/exemplo.py` | filme completo de 16,8 s, com perfume, lente, lata e caixa: copie os trechos |

## Regras que não se quebram
- **Tudo em milímetros.** Z para cima, a frente do produto olha para −Y. Medida inventada é chute: escreva que é.
- **Nenhuma quina viva.** Todo objeto real tem a quina quebrada, e é nela que a luz risca. Toda peça do kit tem esse ajuste.
- **`quadro(c, t)` só depende de `t`.** Nada de sorteio, relógio ou conta acumulada: o render pula para qualquer quadro. Sorteio fixo: `rnd(i)`.
- **Letra e marca nunca saem de IA de imagem.** Use `texto()` ou a arte da pessoa. Gerador erra letra, e letra errada no rótulo derruba tudo.
- **Nunca invente o produto.** Função, selo, certificado, sabor e especificação vêm da pessoa. Se for conceito, o vídeo e a legenda dizem que é conceito.
- **Marca dos outros só com autorização.** Modelar como estudo é uma coisa; publicar anúncio com a marca alheia é outra. Avise.
- **Crédito é dinheiro.** Antes de gerar no Higgsfield, cote e diga o preço. Tudo que é essencial funciona só com o Blender.
- **Mostre, não descreva.** A cada etapa, mande a folha de fotos com uma ou duas linhas de texto.

<!-- build 98f2e03015 -->
