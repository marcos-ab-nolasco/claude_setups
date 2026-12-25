# Mixagem: o arquivo, os volumes e os direitos

## Ordem de trabalho
1. **Música primeiro.** `batidas.mjs` devolve `bpm`, `batida0` e as maiores pancadas. Use `musica.de` para começar no trecho em que as pancadas caem nos acontecimentos do vídeo. Músicas muito rápidas podem sair com metade do andamento (174 vira 87): o compasso continua certo.
2. **Voz, se houver,** sempre à frente. A música abaixa sozinha embaixo dela.
3. **Efeitos por último, e poucos.** Para cada um, responda: que coisa na tela faz esse barulho? Se não houver resposta, corte.

## O arquivo de mixagem
```json
{
  "duracao": 26, "lufs": -14,
  "voz":    { "arquivo": "voz.wav", "t": 0.4, "db": 0 },
  "musica": { "arquivo": "musica.mp3", "de": 12.5, "db": -8, "abaixa": 5, "some": 1.2 },
  "efeitos": [ { "t": 18.0, "som": "boom", "db": 0 }, { "t": 2.72, "som": "clique", "db": -2, "pan": 0.2 } ]
}
```
- `db` de efeito é **relativo ao que já está tocando naquele instante**: -6 discreto, -3 presente, 0 do mesmo tamanho, +3 manda na cena (um ou dois por filme).
- `t` é o instante do **pico** do efeito, não do começo: o whoosh já chega antes sozinho. Para alinhar pelo começo, `"pico": false`.
- Com voz, `musica.db` é relativo à voz (-8 é um bom ponto de partida). `de` pula para o trecho da música.
- Sons do kit: `boom impacto flash riser whoosh_curto whoosh_longo swish pop pop_grave clique tick ding digitar glitch`. São próprios do pack e livres nos seus vídeos. Pode usar qualquer arquivo: ponha o caminho em `som`.

## O que faz diferença
- **Grave precisa de corpo.** Batida de 40 a 60 Hz emociona no fone e some no celular. O `som.mjs` acrescenta harmônicos sozinho e o `confere.mjs` acusa onde ainda some.
- **A queda vale mais que a pancada.** Tire o grave da música 1 a 2 s antes do clímax e devolva junto com ele.
- **Nunca um whoosh em cada corte.** Dois ou três no filme inteiro.
- **Silêncio chega aos poucos:** volume e agudo fechando em 2 a 3 s.
- **Respiração da voz:** não corte o fim das palavras. Emende falas sem buracos grandes; o épico vem da música por baixo, não de pausas entre frases.

## Direitos
A trilha do `trilha.mjs` é gerada em código: pode publicar e monetizar. Serve bem de base e de rascunho; não substitui um compositor. Para música conhecida, use a biblioteca da própria rede na hora de postar e exporte o vídeo só com voz e efeitos.

<!-- v1.0.0+231f1b0283 -->
