# Cenas prontas

Tempos em segundos. `a` é o começo da cena e `b` é o fim. As cenas tocam na ordem dos tempos; não deixe buraco entre elas.

## cenaPrompt: o pedido digitado
```js
const info = cenaPrompt(0, 3, { texto: "faz um filme sobre o meu café", de: .5, ate: 2.3, envia: 2.7, tam: 62 });
```
`de`/`ate` = digitação, `envia` = clique no botão. Guarde o retorno: `formaPrompt(N, info)` dá a nuvem de pontos exatamente em cima do texto, para ele se desfazer.

## cenaFormas: a nuvem que vira tudo (a estrela do kit)
```js
cenaFormas(3, 11, {
  passos: [
    { forma: (N) => formaPrompt(N, info) },                                    // já montada no começo
    { t: 3, dur: 1.6, forma: (N) => Formas.objeto(N, CAM, { esc: 1.2 * UN }), pose: (t) => ({ ry: -.8 + .3 * (t - 3) }) },
    { t: 7, dur: 1.1, ganho: 3, tam: 3, forma: (N) => Formas.texto(N, "2.400", { tam: 300 * UN }) },
  ],
  ui(t) { txt("leg", "pedidos em um dia", { y: MY + 190 * UN, tam: 54 * UN }); },
});
```
**Cada passo:** `t` (quando começa a se formar), `dur`, `forma`, `pose` (`x, y, z, esc, rx, ry, rz`, fixo ou função de `t`), `ganho` (brilho), `tam` (tamanho do ponto), `caos` (quanto espalha no caminho), `giro` (curva do trajeto), `atraso` (0 = todos juntos, .7 = em cascata), `ordem` (0 = sorteado, 1 = varre da esquerda para a direita).

**Formas disponíveis**
| Forma | Uso |
|---|---|
| `Formas.texto(N, "LUZ", { tam, peso, larg, esp, linhas })` | palavra, número, frase |
| `Formas.objeto(N, pontos, { esc })` | `Objetos.filmadora()`, `Objetos.celular()` ou o seu modelo |
| `Formas.curva(N, [4, 6, 5, 9, 22], { w, h })` | gráfico com a área feita de pó |
| `Formas.globo(N, TERRA, { raio, rota: [[lat, lon], [lat, lon]] })` | mundo e trajeto |
| `Formas.svg(N, "M0 0 L…", { w, h, larg })` e `Formas.imagem(N, img, { larg })` | logo |
| `Formas.anel`, `poeira`, `linha`, `ponto` | passagens, começo e fim |

**Objeto próprio:** monte com peças simples em `Objetos.Oficina()` (caixa, cilindro, cone, rolo, aro, haste) ou converta um modelo 3D: `node ferramentas/pontos3d.mjs modelo.glb dados/meu.js --nome MEU` (aceita `.glb` e `.obj`).

## Show de drones (cenaFormas + água)
```js
const LIN = H * .70;
cenaFormas(18, 24, {
  passos: [ { forma: (N) => Formas.linha(N, {}), pose: { y: LIN - MY - 30 * UN } },
            { t: 18.1, dur: 1.5, ordem: .4, forma: (N) => Formas.texto(N, "NORTE", { tam: 300 * UN, peso: 700, larg: W * .86 }), pose: { y: H * .34 - MY } } ],
  agua: (t) => ({ linha: LIN, cidade: pr(t, 18, 19.6), luz: .8, brilho: .8 * pr(t, 18.6, 19.6), cy: H * .33 }),
  ganho: 4.2, tam: 4.3, deriva: 1.4,
});
```
`cidade` de 0 a 1 acende os prédios; 0 deixa só mar. O reflexo é calculado com o que estiver desenhado acima da linha. Funciona melhor com palavras de 3 a 8 letras.

## cenaNoite: estrelas que viram frases
```js
cenaNoite(15, 18, { vira: 16, batidas: [16, 17, 17.5], primeira: "a primeira fornada", frases: ["passou do ponto", "quase", …] });
```
Ótima para esforço, tempo passando, muitas tentativas. Ponha de 12 a 40 frases curtas **reais** da pessoa.

## cenaClipe: a gravação dela
```js
cenaClipe(6, 9, { id: "praia", zoom: [1, 1.06], foco: [.5, .42], cor: { exp: -.2, con: .3, sat: .9 }, entra: "clarao" });
```
Antes, rode `extrai.mjs`. `foco` = onde está o assunto (0 a 1). O kit escurece de leve atrás da legenda. Nunca esconda defeito com efeito: escolha outro trecho.

## cenaTitulo: assinatura
```js
cenaTitulo(24, 26, { nome: "Estúdio Norte", linha2: "estudionorte.com", tam: 110 });
```

## Legenda da narração
Em `filmes/nome.config.js`: `window.LEGENDA = [["a", 3.10], ["porta", 3.24], ["abriu", 3.60, { ate: 4.1 }], …]`. O segundo número é quando a palavra é falada; `ate` fecha antes da próxima. Use `mudo: true` numa cena para escondê-la. Os tempos vêm de uma transcrição com marcação por palavra (Whisper, ou a ferramenta que a pessoa já usa); confira de ouvido palavra repetida e nome próprio.

## Combinações que funcionam
- **Origem:** prompt → objeto → número → título.
- **Bastidor:** clipe real → noite com as tentativas → o produto em pontos → título.
- **Lançamento:** escuro → drones com a promessa → produto em pontos → produto real → título.

<!-- id af052f00c2 -->
