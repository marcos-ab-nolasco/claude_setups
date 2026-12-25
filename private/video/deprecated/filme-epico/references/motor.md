# Motor: como desenhar o que ainda não existe

Coordenadas em px do quadro, `y` para baixo. `W`, `H` = tamanho; `MX`, `MY` = centro; `UN` = 1 nos formatos de 1080 (multiplique tamanhos por ele). Cores em luz linear: use `hex("#RRGGBB")`. Prontas: `BR` (texto), `FUNDO`, `COR` (destaque), `PRETO`.

## Uma cena
```js
cena(a, b, {
  prepara: async () => { … },                    // roda uma vez: texturas, formas
  clipes: (t) => [["id", quadro, "apelido"]],    // quadros de gravação que a cena precisa
  N: (t) => t < a + .4 ? 24 : 4,                 // subquadros (motion blur)
  pos: (t) => ({ k: .3, lim: .2, cla: 0, clac: BR, fim: 1 }),
  faz(t, D, q, T0) { … return FUNDO; },          // desenha e devolve a cor de fundo
  ui(t) { txt("nome", "texto", { … }); },        // texto nítido por cima (sem motion blur)
  mudo: false, sombra: 1,                        // legenda: esconder, força da sombra
});
```
- `faz` roda uma vez por **subquadro**: `t` é o instante do subquadro, `T0` o do quadro. Decisões de "qual parte estou" usam `T0`; posições usam `t`.
- `pos`: `k` força do brilho (0 a ~1), `lim` a partir de que luz brilha, `cla` clarão (0 a 1) na cor `clac`, `fim` 0 = preto.
- Peso: cada subquadro redesenha tudo. Parado, 1 a 6; em movimento, 16 a 28.

## Desenho (`D`)
| Chamada | Faz |
|---|---|
| `D.ponto(x, y, raio, a, cor, soma)` | disco |
| `D.anel(x, y, raio, traço, a, cor)` | circunferência |
| `D.caixa(x, y, meiaLarg, meiaAlt, raio, traço, a, cor)` | retângulo só com borda |
| `D.f(x, y, meiaLarg, meiaAlt, { c, r, a, soft, rot })` | retângulo cheio, com canto `r` e borda macia `soft` |
| `D.linha(x0, y0, x1, y1, traço, a, cor)` | reta |
| `D.brilho(x, y, raio, a, cor)` | luz redonda que soma |
| `D.clipe(q.apelido, { z, foc, exp, con, sat, vig, rot, des, pos })` | gravação |
| `D.img(nome, x, y, w, h, a, cor)` | textura criada com `G.setTela(nome, canvas)` |
| `D.tela(programa, uniformes, { tex, add })` | shader de tela cheia |
| `D.pontos(nuvem, uniformes)` | nuvem própria |
| `D.copia()` | guarda o que já foi desenhado em `G.CO` (reflexo, refração) |

`a` = opacidade (0 a 1). Cor é sempre a última ou a penúltima e aceita valor acima de 1: em luz linear, isso vira brilho.

## Texto
- Nítido e parado: `txt("id", "frase", { x, y, tam, peso, a, b, s, esp, cor, num, larg, alinha, sombra })` dentro de `ui`. `b` = desfoque, `s` = escala, `esp` = espaçamento em em.
- Que voa rápido: `G.texto("nome", "FRASE", px, peso)` vira textura; desenhe com `D.letra("nome", cx, cy, escala, a, cor)` dentro de `faz`, e ele ganha motion blur.
- `larg("frase", tam, peso)` mede a largura.

## Shader de tela cheia
```js
const LUZ = G.prog(G.FV, G.HASH + `in vec2 xy; out vec4 o; uniform float T; uniform vec3 cor;
void main(){ float d = length(xy - vec2(540., 960.)); o = vec4(cor * exp(-d * .004) * (.9 + .1 * sin(T)), 1.); }`);
// dentro de faz:
D.tela(LUZ, { T: t, cor: COR });
```
`xy` já vem em px. `G.HASH` traz `h11`, `h21`, `h41` (sorteio fixo). Devolva luz linear e alfa multiplicado.

## Nuvem de formas fora da cenaFormas
```js
const nv = Nuvem(60000), A = Formas.texto(60000, "SIM"), B = Formas.anel(60000);
nv.desenha(D, { de: A, para: B, u: pr(t, 2, 3), poseDe: { y: -80 }, posePara: { rz: t }, T: t, tam: 2.6, ganho: 1.4, abertura: .02, foco: 0 });
```
`abertura` + `foco` = profundidade de campo (px de desfoque por px de distância do plano em foco). `livre: [x, y, meiaLarg, meiaAlt]` escurece os pontos ali para o texto respirar.

## Curvas e tempo
`pr(t, a, b)` progresso de 0 a 1 · `lerp` · `clamp` · `Z.o2 o3 o4 expo io2 io3 i2 i3 lin` · `kf([[t, valor, "curva"], …], t)` quadros-chave · `mcr([[x, y], …], x)` curva que passa por todos os pontos sem exagerar · `compasso(n)` segundo em que começa o compasso · `pulso(t, t0, d)` pancada que apaga sozinha · `rnd(i, s)` e `semente(n)` sorteio fixo.

## Desempenho
- 60 mil a 90 mil pontos rendem cerca de 0,1 a 0,2 s por quadro num notebook com GPU. Sem GPU funciona, só demora mais.
- `--processos 2` ou `3` divide o render; mais que isso costuma travar a máquina.
- Sem placa de vídeo, as ferramentas avisam e passam sozinhas para o processador: demora mais e sai igual. Para forçar: `ANGLE=swiftshader`.

<!-- ref 8f5a378ebc -->
