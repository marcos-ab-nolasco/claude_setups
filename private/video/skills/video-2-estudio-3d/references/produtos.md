# Que produto é? A rota e as peças

Primeiro decida de onde vem a forma. Depois copie o modelo do kit que mais se parece.

| Rota | Quando | Como |
|---|---|---|
| **Por medida** | o produto tem forma de gente que projeta: tornear, dobrar, encaixar. É a maioria. | você escreve `modelos/nome.py` com as peças de `pecas.md` |
| **Arquivo da fábrica** | a pessoa tem CAD (STEP, STL, OBJ) ou um modelo comprado | peça exportado em STL, OBJ, GLB ou FBX e rode `importa` |
| **Foto que vira 3D** | forma orgânica: tênis, bicho, comida, boneco, escultura, estofado | Higgsfield ou escaneamento com o celular, depois `importa` (`higgsfield.md`) |
| **Mista** | quase sempre a melhor: corpo orgânico gerado, e logo, rótulo, tampa e parafuso feitos por medida em cima | `importa` + `texto`, `rotulo`, `torno` |

## Por tipo de produto
| Produto | Comece por | Peças principais | O que vende |
|---|---|---|---|
| Perfume, sérum, esmalte, vela | `modelos/frasco.py` | `recipiente`, `conteudo`, `tubo`, `chapa` (tampa) | a espessura do vidro e a luz que atravessa o líquido |
| Lata, garrafa, squeeze, spray, pote | `modelos/lata.py` | `torno`, `rotulo`, `gotas`, `texto` em pé | o risco de luz que desce pelo corpo; as gotas, se for gelado |
| Lente, relógio, caneta, lanterna, torneira, fone | `modelos/lente.py` | `torno`, `serrilha`, `vidro_lente`, `iris`, `engrenagem` | a quantidade de peça: abra no eixo |
| Celular, tablet, controle, caixa de som, carregador | `modelos/_novo.py` | `chapa`, `moldura`, `tela_acesa`, `placa_eletronica`, `bobina`, `fura` | a quina, a tela com a interface de verdade, o miolo |
| Caixa, kit, presente, embalagem | `modelos/caixa.py` | `caixa_aberta`, `arte_na_face`, `fura` (berço) | a tampa subindo devagar |
| Joia, anel, medalha | `modelos/_novo.py` | `torno`, `chapa`, `vidro_lente` (pedra), `texto` com `esp` | macro, ouro polido, fundo preto |
| Bolsa, cinto, coleira, mochila | `modelos/_novo.py` | `fita`, `costura`, `chapa` com couro, `parafuso` | a trama e o ponto da linha de perto |
| Móvel, luminária, objeto de casa | `modelos/_novo.py` | `caixa`, `tubo`, `torno`, `madeira`, `tecido` | `estudio('janela')`: sol de lado e chão claro |
| Peça técnica, ferramenta, máquina | CAD da fábrica | `importa`, `corte`, `raio_x` | o funcionamento: corte e explodida |
| Tênis, roupa, comida, pelúcia | Higgsfield ou escaneamento | `importa`, `texto`, `rotulo` | textura; filme de longe e de perto com a foto real |
| Aplicativo, curso, serviço | não é produto físico | use a skill `video-2-filme-particulas` | a história |

## Perguntas que resolvem quase tudo
Mande em uma mensagem só, e só as que faltam:
1. Três fotos: de frente, de lado e de cima, com o produto inteiro e luz comum.
2. Altura, largura e fundo em milímetros (régua serve).
3. De que é feito cada pedaço? Fosco ou brilhante?
4. A arte do rótulo ou o logo em arquivo (PNG grande, SVG ou PDF).
5. O que a pessoa tem que sentir, e onde o vídeo vai passar.

Sem foto nem medida, desenhe um produto genérico da categoria, diga que é genérico e use medidas comuns do mercado: lata de 355 ml tem uns 58 mm de diâmetro e 150 de altura; celular, 75 × 150 × 8; caixa de anel, 55 × 55 × 45.

<!-- v1.0.0+d5b067aa35 -->
