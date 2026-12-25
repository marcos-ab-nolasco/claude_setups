# Render e som

## Quanto tempo leva
Meça antes de prometer: o próprio `render` mostra o tempo por quadro e quanto falta. Referência de um Mac com chip M5, em 1080p com 40 amostras: 4 a 5 s por quadro com metal e plástico, 10 a 12 s com vidro e líquido em macro. Um filme de 8 s a 60 quadros por segundo tem 480 quadros: cerca de 40 minutos.

| Quer | Use |
|---|---|
| ver o movimento logo | `--rapido` (metade do tamanho, sai em poucos minutos) |
| quase igual, bem mais rápido | `--escala 75` |
| metade dos quadros | `--fps 30` |
| só um pedaço | `fotos --de 3 --ate 5 --n 12` |
| mais limpo em vidro e sombra | `--amostras 80` |
| outro formato | `--formato 9x16` (ou `16x9`, `1x1`, `4x5`; vários com vírgula) |
| começar do zero | `--zera` |

Os quadros ficam em `saida/quadros/`. Mudou o filme? Use `--zera`, senão ele aproveita os antigos. Aprovado, pode apagar a pasta.

**Deixe o computador na tomada e sem dormir.** No Mac: `caffeinate -i node 3d.mjs render nome`. Se ele cair, o comando recomeça sozinho; se fechar, rode de novo.

**Sem placa de vídeo** funciona, só que bem mais devagar: trabalhe em `--rapido` e `--fps 30`. `BLENDER_CPU=1` força o processador quando a placa dá problema.

**Um Blender por vez.** Duas cenas renderizando juntas disputam a memória da placa: fica mais lento e pode cair. Não abra folha de fotos enquanto o filme renderiza.

## Granulado ou manchado?
- Mancha que treme em vidro: suba `amostras` para 80.
- Pontos brancos que piscam: alguma luz pequena e forte demais. Aumente o painel e baixe a força.
- Letra serrilhada: está pequena demais na tela. Aproxime a câmera ou aumente a letra.

## Som
`SOM` é uma lista dentro do filme. Cada linha é `(segundo, 'som', dict(ajustes))`. Tudo é calculado na hora: não há arquivo, nem direito autoral.

| Som | Para | Ajustes |
|---|---|---|
| `clique` | botão, peça pequena encaixando | `tom`, `peso` |
| `encaixe` | tampa, ímã, peça que fecha | `tom`, `peso` |
| `vidro`, `metal` | toque que ressoa | `tom`, `dura` |
| `catraca` | anel girando, rosca | `dur`, `n` |
| `obturador` | câmera, flash, íris | |
| `sopro` | câmera andando, peça voando | `dur`, `de`, `ate` (Hz), `meio`, `corre` |
| `varre` | a linha de luz que transforma | `dur`, `tom` |
| `gelado` | lata, gota, gás | `dur` |
| `papel`, `tampa` | caixa abrindo e fechando | `dur` |
| `grave` | peso na virada; um ou dois por filme | `de`, `ate`, `dura` |
| `corda`, `nota`, `fundo`, `batida` | a música | `nota`, `notas` (números MIDI), `curva`, `bpm` |

Todos aceitam `db` (volume, −6 é normal), `pan` (−1 esquerda a 1 direita) e `sala` (eco, 0 a 1).

```python
SOM = [(0, 'fundo', dict(dur=8, db=-12)), (4.8, 'encaixe', dict(db=-6)), (4.8, 'grave', dict(db=-12))]
```

`node 3d.mjs som nome` refaz só o som. O volume final sai em −14 LUFS, o das redes.

**Música da pessoa:** `render nome --musica trilha.mp3 --musica_db 3`. O número é quantos decibéis a música fica acima dos sons do filme. `--musica_de 12` começa no segundo 12 dela. Só use música que a pessoa tem direito de publicar.

**Regra do som de produto:** cada contato visível tem um som, no quadro exato. Silêncio antes do clique vale mais que volume.

<!-- build ade7e6f69c -->
