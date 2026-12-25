# Motor: as funções

Um vídeo é uma pasta: `videos/<nome>/` com `roteiro.txt`, `filme.js` e `index.html`. O `filme.js` termina com:
```js
const FILME = { duracao: T.fim, fps: 60, fontes: ["330 60px Fina"], desenha, som, prepara: async () => { FOTO = await carrega("assets/x.png"); } };
```
`desenha(t, c)` recebe o segundo e o contexto do canvas (1080 × 1920) e pinta o quadro inteiro. `prepara` é opcional e roda
uma vez. Todas as fontes usadas precisam estar em `fontes`, no formato "peso tamanho nome".

## Tempo e voz (`motor/base.js`)
- `fala(linha, palavra, atraso)` → segundo em que a palavra é dita. Linhas contam do 0. `fala(2, "gráfico")`, `fala(2, 0)` (a
  primeira), `fala(2, -1)` (a última), `fala(2, "um#2")` (a segunda vez), `fala(2, "gráfico", -.1)`.
- `fimDaFala(linha)`. Para o fim do vídeo: `fimDaFala(última) + 1` a `1.5`.
- `semVoz([[.3, "Primeira frase"], [2.4, "Segunda"]])` → vídeo só com texto: as palavras entram a cada .16 s.
- No `roteiro.txt`: `@4.2 Frase` fixa o segundo em que ela começa; `Frase [0.8]` fixa a pausa depois dela.

## Movimento (`motor/base.js`)
- `trilho([[quando, valor], [quando, valor, duração, quique], …])` → função de t. As mudanças se somam. No lugar do quique:
  `"viaja"` (parte e chega macio) ou `"reto"`.
- `trilhoLog(…)`: igual, para zoom. `mola(t, resposta, quique)`: 0 → 1 a partir de t = 0. `viaja(t, a, b)` e `faz(t, a, b)`: 0 → 1
  entre dois segundos, macio ou em linha reta.
- `lerp`, `clamp`, `suave`, `deriva(t, semente, período)`, `ruido(x, y, z)`, `rnd(i)`.

## Cor e formas (`motor/base.js`, `motor/formas.js`)
- `mistura(corA, corB, u)`, `alfa(cor, a)`. Cores em `#RRGGBB`.
- `pilula(c, x, y, w, h, raio)` e `bola(c, x, y, r)`: só o caminho, centrado em (x, y). Depois, `c.fill()` ou `c.stroke()`.
- Contornos, listas de pontos centradas em (0, 0): `contorno("M12 2…", { tam })` (um caminho de SVG, de um traço só),
  `circulo(r)`, `caixa(w, h, raio)`. `casa(A, B)` alinha B com A (uma vez, fora do desenho). `vira(A, B, u, { escorre, de })`,
  `gira(P, graus, k)`, `pinta(c, P)`.
- `anel(i, n, b, { passo, raio, y })`: fila reta que fecha em círculo.
- `RECORTE.circulo | faixas | lamina | porta | setor | forma`: entre `c.save()` e `c.restore()`, o que vier depois só aparece dentro.
- `conta(t, quando, duração, de, até)`: número que corre. Ao escrever, `fixo: 1`, para não tremer.

## Texto (`motor/base.js`, `motor/letras.js`)
- `frase(c, t, linha, { entra, forte, y, tam, larg, fonte, peso, entre, cor, acento, ate })`: a linha da narração, palavra por palavra,
  na hora da voz. Sai sozinha antes da próxima. Quebra em linhas se não couber em `larg`; três ou mais pedem uma frase mais curta.
- `escreve(c, "texto", x, y, { tam, peso, fonte, entre, cor, alinha, a, fixo, letra })`: texto livre. `alinha`: `"esq"`, `"meio"`, `"dir"`.
  `letra: (i, n) => ({ x, y, a, s, sy, b, g, cor })` mexe em cada letra: x e y em "em", a opacidade, s escala, b desfoque em px,
  g giro em graus.
- `mede("texto", { fonte, peso, entre }).w * tam` → largura em px.

## Imagem e objeto
- `foto(c, img, x, y, w, h, { r, zoom, dx, dy, a })`: preenche a caixa; `zoom` e `dx`/`dy` (−1 a 1) movem a imagem dentro dela.
- `celular(c, img, x, y, altura, { cor, sombra })`: aparelho chapado com um print em pé.
- `dedo(c, t, quando, x, y, { de, claro })`: toque que chega, aperta no segundo `quando` e some.
- `torno({ perfil, alto, raio, rotulo })` (`motor/torno.js`): frasco, lata, copo, vela. Crie em `prepara` e, no desenho, chame com
  `{ giro, tomba, corte, claro, pele, acento }`; devolve um canvas para `c.drawImage`. `pele` é um canvas com o rótulo.
  `proj3(x, y, z, tomba)` usa a mesma lente: linhas do 2D encaixam no objeto. Veja `LATA` e `rotulo()` no filme de exemplo.

## Comandos
`python3 reels.py` lista todos. Para olhar o miolo de uma passagem:
`python3 reels.py fotos <nome> "3.8,3.9,4.0,4.1,4.2,4.3"`. Aberto no navegador (`ver`), clique começa, espaço pausa, setas andam um
quadro e `#t=4.2` no endereço para em 4,2 s.

## Cuidados
- `c.filter = "blur(…)"` e sombra grande custam caro por quadro. Use em letra e em um ou dois objetos, não em 60 itens.
- Contorno com furo (a letra "O", um anel) não passa por `vira`: use duas formas ou `c.clip("evenodd")`.
- Salve e restaure: todo `c.save()` tem um `c.restore()`.

<!-- rev fb381ffed5 -->
