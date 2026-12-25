# Receber e entregar arquivos 3D

## Receber
```
node 3d.mjs importa caixa.stl --tam 180 --faces 80000 --nome caixa
```
Aceita glb, gltf, fbx, obj, stl, ply, usd e usdz. Ele mostra medidas, triângulos, pontos soltos, bordas abertas e encontros de três faces; junta pontos repetidos, conserta as faces viradas, simplifica e guarda em `modelos/caixa.glb`, na escala certa.

- **Sempre diga `--tam`** (a maior medida real, em mm). Cada programa exporta numa escala.
- **`--faces`**: 50 a 100 mil basta para filme; 20 a 40 mil para celular.
- **Nasceu deitado ou de costas?** `--gira 90,0,0` (graus em X, Y e Z).
- **STEP e IGES** (CAD de fábrica) não abrem direto: peça STL, OBJ ou GLB a quem desenhou, ou converta no FreeCAD, que é grátis.
- Arquivo de loja ou de biblioteca: confira se a licença permite uso comercial.

## Entregar
| Para | Comando | Sai |
|---|---|---|
| site (gira com o dedo) | `exporta nome --para web` | `.glb` |
| ver na mesa pelo iPhone | `exporta nome --para ar` | `.usdz` |
| Unity, Unreal | `exporta nome --para jogo` | `.fbx` |
| impressora 3D | `exporta nome --para impressao` | `.stl` em milímetros |
| continuar no Blender | `exporta nome --para blend --t 8` | `.blend` com a cena do segundo 8, texturas dentro |

`nome` é um modelo de `modelos/` ou um arquivo. No `blend`, pode ser também um filme.

**O que muda fora do Blender:** risco de metal escovado, relevo de plástico e desvio de luz no vidro são calculados na hora pelo Blender e não viajam no arquivo. Cor, metal, aspereza, arte e forma viajam. Diga isso à pessoa antes: o modelo no site é mais simples que o do vídeo.

**Para site:** mantenha abaixo de 5 MB. Está pesado? Diminua `n` nos `torno`, tire o miolo que não aparece e exporte de novo. Para mostrar na página:
```html
<script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js"></script>
<model-viewer src="garrafa.glb" ios-src="garrafa.usdz" ar camera-controls auto-rotate shadow-intensity="1" style="width:100%;height:480px"></model-viewer>
```

**Para imprimir:** o comando avisa se há borda aberta. Parede mínima de 1,2 mm em filamento e 0,6 em resina; letra em relevo, 0,5 mm ou mais de altura (`texto(..., esp=.6)`); letra sem espessura fica de fora do arquivo. Peça com várias partes pode sair em vários arquivos: exporte um modelo por peça. Vidro e líquido não se imprimem.

<!-- ref d20c7c9841 -->
