# As peças

Veja todas em `pecas.jpg`. Medidas em milímetros, Z para cima, frente olhando para −Y. Toda peça aceita `mat=` (nome do catálogo ou material pronto) e `pai=` (um grupo). O que se anima é o grupo:

```python
tampa = grupo('tampa', produto)        # um ponto invisível que carrega peças
anel('aro', 20, 24, 60, 64, 'aco', tampa)
poe(tampa, z=30, gz=45)                # dentro de quadro(): sobe 30 mm e gira 45 graus
```

## Contornos (listas de pontos, sem Blender)
- `ret(largura, altura, raio)`: retângulo com o canto contínuo de celular. `e=2` no fim dá o canto redondo comum.
- `circulo(r)`, `elipse(a, b)`, `arco(cx, cy, r, de, ate)`, `helice(r, altura, voltas)`.
- `cantos([(x, y), (x, y, raio), ...])`: desenha qualquer perfil e arredonda cada canto no raio dado. É a função mais usada: quase todo produto nasce dela.
- `desloca(contorno, d)`: engorda ou encolhe (parede, moldura, folga).
- `Caminho(pontos, fecha=True)`: linha por onde corre fita, cabo ou costura.

## Corpos
| Peça | Serve para | Exemplo |
|---|---|---|
| `torno` | tudo que é redondo em volta de um eixo | `torno('corpo', cantos([(0, 0), (30, 0, 2), (30, 90, 6), (0, 90)], 8, False), 'aluminio', g, fecha=False)` |
| `anel`, `cilindro`, `esfera` | aro, pino, botão | `anel('aro', 20, 24, 0, 3, 'aco', g, ch=.4)` |
| `chapa` | corpo de contorno livre: aparelho, capa, sola, chip | `chapa('corpo', ret(75, 150, 14), 0, 8, 'titanio', g, borda=1.6, baixo=1.6)` |
| `chapa(..., dobra=raio)` | a mesma chapa curvada: tela curva, encosto | `dobra=80` |
| `moldura` | chapa com abertura: aro de tela, bisel | `moldura('m', ret(75, 150, 14), ret(70, 145, 12), 0, 8, 'aco', g)` |
| `caixa` | bloco com quina macia | `caixa('b', 60, 40, 20, 'madeira', g, r=3)` |
| `casca` | pilha de contornos: garrafa quadrada, formas que mudam de seção | veja `recipiente` em `estudio/pecas.py` |
| `malha` | vértices e faces na mão | último recurso |

`torno` com `fecha=True` (o padrão) espera um perfil fechado, com espessura. Com `fecha=False`, o perfil vai do centro ao centro e faz um corpo cheio. Com `de` e `ate`, sai só uma fatia, com a face tampada.

## Detalhe
| Peça | Serve para |
|---|---|
| `serrilha(nome, r, z0, z1, n, prof, mat, pai, tipo)` | pegada de anel, tampa, botão: `'ranhura'` ou `'diamante'` |
| `parafuso(nome, d, mat, pai, tipo)` | cabeça `'allen'`, `'cruz'` ou `'fenda'` |
| `engrenagem`, `mola_fio`, `bobina`, `iris` | miolo de máquina, lente, carregador |
| `placa_eletronica(nome, contorno, chips)` | placa com trilha, contato dourado e componentes |
| `tubo(nome, pontos, r)` | cabo, cano, aro de arame, alça |
| `fita(nome, caminho, largura, espessura)` + `costura` | alça, cinto, coleira, cabo chato, com ponto de linha um por um |
| `em_volta(peca, n, raio, z)` e `copia(peca)` | repetir sem pesar |
| `fura(peca, molde1, molde2, ...)` | furo, encaixe, entrada de cabo. Os moldes somem. `junta=True` soma em vez de tirar |

## Vidro, líquido, embalagem
- `recipiente(nome, fora, dentro, altura, base, boca, alt_boca)`: vidro com parede de verdade. A base grossa é o que dá cara de caro.
- `conteudo(nome, dentro, base, nivel, liquido('#cfdaff', 40))`: o líquido. O segundo número é quantos milímetros de líquido a luz atravessa até chegar naquela cor: menor, mais escuro.
- `vidro_lente(nome, r, frente, tras, esp, lente('verde'))`: lente óptica, pedra lapidada em gota, tampa de relógio.
- `rotulo(nome, r, z0, z1, 'arte.png', pai)`: a arte em volta do corpo redondo. A arte tem de ter a proporção da volta: largura = 2 × 3,1416 × raio, altura = z1 − z0. `de` e `ate` limitam o arco (a frente é −90).
- `gotas(nome, onde, n, tam)`: gelado. `onde(u, v)` diz o ponto e a normal da superfície; copie de `modelos/lata.py`.
- `caixa_aberta(nome, l, a, h, esp, mat, pai, vira=True)`: tampa ou fundo de caixa rígida. `arte_na_face` cola a arte em cima.
- `tela_acesa(nome, l, a, r, 'tela.png')`: vidro aceso com a interface de verdade.

## Texto
`texto(nome, 'LUZ', 6, 'tinta-branca', pai, mapa)`. O número é a altura da letra maiúscula em milímetros. O mapa diz onde ela assenta:

| Mapa | Onde |
|---|---|
| `no_plano((x, y, z))` | em cima, deitada, lida de frente |
| `no_plano((x, y, z), **EM_PE)` | na face da frente, em pé |
| `no_cilindro(r, z)` | em volta de um corpo redondo |
| `no_cilindro_em_pe(r, z)` | subindo pelo corpo, como em lata |
| `na_face(r, z)` | em volta de um aro visto de cima, como em lente e mostrador |

Com `esp=` e sem mapa, a letra ganha espessura: relevo, letreiro, chaveiro. Aí ponha no lugar com `poe(letra, x, y, z, gx=90)`. Deixe 0,03 a 0,05 mm de folga entre a letra e a superfície, senão as duas brigam e a letra pisca.

## Quando der errado
- **Faces pretas ou buraco:** o contorno está no sentido contrário. Desenhe no anti-horário visto de cima.
- **`fura` não furou:** as duas peças precisam ser fechadas, e o molde tem de passar um pouco da superfície.
- **Brilho quebrado numa curva:** aumente `n` no `torno` ou nos `cantos`.
- **Peça facetada:** aumente `liso=` (graus até onde a quina vira curva).

<!-- v1.0.0+1b56cf3d65 -->
