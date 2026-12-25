# Estilos

Cada estilo é um dicionário em `scripts/estilos.py`. Os prontos:

| estilo | andamento | volume do drop | como soa |
|---|---|---|---|
| trap | 130–160 | -9,5 LUFS | bumbo grave e 808 que desliza, chimbal em rolos, voz dobrada, meio tempo |
| phonk | 125–145 | -8,5 | 808 sujo, sino (cowbell) em padrão, palma, voz "monstro" (oitava e quinta abaixo, distorcida) |
| funk | 128–136 | -8,5 | tamborzão (bumbo e percussão sincopados), 808, voz picotada, quase sem sala |
| house | 120–128 | -9,5 | bumbo em todo tempo, palma no 2 e 4, chimbal aberto no contratempo, acordes em estocada |
| techno | 128–142 | -9 | bumbo reto, baixo ácido, sala grande, voz picotada |
| hardstyle | 148–160 | -8,5 | bumbo distorcido afinado no tom, parede de serras, voz monstro |
| drum and bass | 170–176 | -9 | quebrada rápida, baixo reese, tapete de acordes |
| reggaeton | 88–102 | -9,5 | dembow (bumbo reto e caixa 3+3+2), dedilhado |
| lofi | 70–90 | -13 | bumbo e caixa macios, piano elétrico, balanço, topo cortado, chiado de disco |
| synthwave | 96–118 | -10,5 | baixo em colcheias de serra, tapete, sala grande |
| disco | 112–124 | -10 | quatro no chão, baixo de oitavas, bateria original misturada |
| ambiente | 60–100 | -16 | sem bateria, tapete e voz lenta com eco longo |
| trailer | 70–100 | -10 | tambores, parede de serras, impactos, voz dobrada |
| lento com eco | original × 0,84 | -13 | "slowed + reverb": tudo mais lento e mais grave, com sala longa |
| acelerado | original × 1,25 | -10 | "sped up"/nightcore |

Apelidos aceitos: slowed, slowed reverb, nightcore, sped up, dnb, lo-fi, funk brasileiro, funk mandelão, eletrônica, edm,
ambient, cinemático, épico, anos 80.

## Estilo próprio
Um `.json` com só o que muda; o resto vem do estilo `base` que você indicar (ou do padrão):
```json
{"base": "house", "bpm": [122, 124], "som_bumbo": "grave", "baixo": "reese",
 "chimbal": ["5.3.5.3.5.3.5.3.", "5.3.5.3.5.3.5678"], "voz": "picada", "volume": -9}
```
Use: `--estilo "<caminho>/meu-estilo.json"`.

Campos:
- `bpm`: faixa [mín, máx]. O plano escolhe o mais perto do original (ou do dobro, ou da metade) dentro dela.
- Batida, 16 passos por compasso (um caractere por semicolcheia): algarismo 1–9 é a força, ponto é silêncio. Uma lista
  de padrões se reveza compasso a compasso. Chaves: `bumbo caixa palma chimbal aberto perc`.
  Ex.: bumbo em todo tempo `"9...9...9...9..."`; caixa no 2 e no 4 `"....9.......9..."`.
- Kit gravado: `kit` diz qual gravação da pasta `sons/` toca em cada instrumento, ex.:
  `{"bumbo": "clube", "caixa": "acustica", "palma": "palmas", "chimbal": "acustico", "aberto": "acustico", "perc": "conga"}`.
  bumbo: 808, acustico, clube, soul, orquestra. caixa: 808, acustica, grande, seca, soul, aro.
  palma: palmas, uma, 808, grupo. chimbal: 808, acustico, soul. aberto: 808, acustico, soul.
  perc: conga, sino, estalo, maraca, ferro, tom (tons e tímpano). Valor `""` ou instrumento fora do `kit` = sintetizado.
  O 808 gravado entra sozinho quando `baixo` é 808 ou sujo; o piano gravado, quando `acorde` é piano.
- Timbres sintetizados (quando o instrumento não está no `kit`): `som_bumbo` (seco, grave, quatro, macio, curto, sujo,
  hard; sujo também estoura o bumbo gravado), `som_caixa` (caixa, macia, palma, aro), `som_perc` (conga, sino, estalo).
- Graves: `baixo` (redondo, 808, sujo, reese, acido, serra), `notas_baixo` (padrão de 16 passos), `oitava_baixo` (0 ou 1),
  `salto` (1 = alterna oitavas, estilo disco).
- Acordes: `acorde` (tapete, piano, estocada, parede, dedilhado, ou "" para nenhum), `notas_acorde` (padrão),
  `progressao` (graus da escala, de 0 a 6, usados quando o material não tem harmonia própria), `modo` (menor ou maior).
- Voz: `voz` (limpa, dobrada, monstro, picada, lenta).
- Mixagem: `bomba` (0–1, quanto o resto abaixa a cada bumbo), `balanco` (0–1, swing), `sala` (quantidade de eco),
  `grave` e `brilho` (dB), `corte_topo` (Hz), `chiado` (1 = ruído de disco), `volume` (LUFS final),
  `mix` (ajuste em dB por canal, ex.: `{"perc": 3, "voz": 1.5}`), `original` (`{"harmonia": 1, "bateria": 0.35}`: quanto
  do original fica por baixo).
- `curva`: o jeito do estilo nos graves e agudos, em dB por oitava (30, 60, 120, 250, 500, 1k, 2k, 4k e 8k Hz), somado à
  curva de música mixada que a mixagem persegue sozinha. Ex.: trap `[1.5, 1, 0, 0, 0, 0, 0, 0, 0]` (mais sub), lofi
  `[.5, 0, 0, 1, 1, 0, -2, -5, -9]` (abafado). Para "mais brilho", suba as três últimas; "mais grave", as duas primeiras.
- `fita`: fator de velocidade; liga o modo "fita" (sem arranjo, só a música inteira mais lenta ou mais rápida).

## Ler um pedido do usuário
- "mais pesado": `bomba` maior, `som_bumbo` grave ou sujo, `voz: monstro`, `volume` -8.
- "mais limpo / mais leve": `voz: limpa`, `bomba` 0,3, `sala` maior, tirar `perc`.
- "mais rápido": `--bpm` maior, ou o estilo acelerado.
- "dá pra dançar": house ou funk; "pra treino": phonk ou hardstyle; "pra estudar": lofi.
- "o refrão é a parte X": troque `gancho` no plano pela frase certa do `RESUMO.md`.
- "a voz some": `mix: {"voz": 2}` e `bomba` menor; "a voz está robótica": andamento mais perto do original (`--bpm`).

<!-- build 754563d528 -->
