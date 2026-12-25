# Som

O som mora no `filme.js`, com os mesmos tempos da imagem. Mudou a voz ou uma passagem, o som muda junto.
```js
const som = {
  trilha: { bpm: 112, acordes: [[0, "Am9"], [T.vira, "Fmaj9"]], partes: [[0, "respira"], [T.vira, "batida"], [T.fim - 1, "solta"]] },
  efeitos: [{ t: T.aperta, som: "clique", db: -4 }, { t: T.vira + .1, som: "whoosh_curto", db: -7, pan: -.2, vel: 1.1 }],
};
```

## Trilha
O kit compõe uma para o vídeo, livre de direitos. As partes mudam nos seus tempos, então a batida entra com a imagem.
- **Partes:** `respira` (só o piano), `tique` (relógio e baixo), `sobe` (arpejo), `batida`, `abafa` (tudo atrás de uma porta),
  `cheia`, `solta` (o fim). Um vídeo curto usa 3 a 6. Guarde a `batida` para a virada; use `abafa` logo antes do ponto forte.
- **Acordes:** pelo nome (`C`, `Am9`, `Fmaj9`, `G6`, `Em7`, `Dsus2`). Um a cada 2 s. Quatro que se repetem já bastam.
- **Andamento:** 92 a 104 calmo, 108 a 120 vivo. Faça a passagem mais forte cair num tempo: `(instante × bpm ÷ 60)` perto de um
  número inteiro, de preferência múltiplo de 4.
- **Música da pessoa:** `musica: { arquivo: "trilha-dela.mp3", db: -9, abaixa: 5 }`, com o arquivo em `audio/` e sem `trilha`. Confirme que
  ela pode usar.
- **Sem música:** tire `trilha`. Serve para quem vai pôr a música em alta pelo próprio aplicativo.

## Efeitos
Regra: **um som para cada movimento que se vê, e nenhum a mais.** Se o espectador não consegue apontar de onde veio, tire.

| Som | Para | dB |
|---|---|---|
| `clique` | dedo, botão, encaixe seco | −3 a −6 |
| `tick` | itens em cascata, ponteiro, contador | −5 a −9 |
| `pop` / `pop_grave` | algo nasce, estica, finca | −5 a −9 |
| `swish` | troca rápida, lâmina, faixa | −6 a −10 |
| `whoosh_curto` | passagem de um estado a outro | −5 a −9 |
| `whoosh_longo` | câmera que mergulha ou recua | −4 a −7 |
| `impacto` | a batida entra, algo grande pousa | −4 a −6 |
| `boom`, `riser` | uma vez por vídeo, se tanto | −6 a −10 |
| `ding` | confirmação, brilho | −12 a −16 |
| `digitar`, `flash`, `glitch` | só quando a cena é isso | −6 a −10 |

- `db` é relativo ao que já toca naquele instante: 0 = do mesmo tamanho; −6 = bem atrás.
- O sopro começa um pouco antes da passagem; o pico dele cai no meio dela. A ferramenta já alinha o pico em `t`.
- `pan` acompanha o lugar na tela (−1 a 1; fique entre −.6 e .6). `vel` muda o tom: em sons repetidos, varie de .85 a 1.2 para
  ninguém ouvir o mesmo duas vezes. Subindo aos poucos, vira tensão.
- Em cascata, um som para cada 4 ou 5 itens basta.

## Voz e volume
- A voz manda. A trilha desce 5 dB quando ela fala, e tudo sai em −14 LUFS, com pico abaixo de −1.
- Ouça no alto-falante do celular: grave que some ali não conta. O `render` avisa.
- Voz própria: mais perto do microfone, lugar com tecido (armário, carro), uma tomada só. O kit encurta as pausas longas.

<!-- ref 13ff0ae3be -->
