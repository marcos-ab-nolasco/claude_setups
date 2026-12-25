# Ajustes

`"$PY" "$C" ajustar P chave=valor chave=valor`. Tudo tem um padrão bom; mude só o que tem motivo. Valor vazio (`zoom.12=`) desfaz. As escolhas ficam em `decisoes.json`, na pasta do projeto.

## Por destino
| Vídeo | Comece com |
|---|---|
| Reels, TikTok, Shorts | `formato=9:16 ritmo=rapido` (conversa séria: `natural`) |
| Anúncio | `formato=9:16 ritmo=rapido legenda.estilo=caixa` e o benefício como `gancho` |
| Feed | `formato=4:5` |
| YouTube, aula | `formato=16:9 ritmo=natural legenda.estilo=nenhuma` (suba o `.srt`) |
| Depoimento | `ritmo=calmo legenda.estilo=limpa zoom.forca=0.6`. A hesitação de quem conta algo verdadeiro convence: devolva com `manter` |
| Vai terminar em outro editor | `montar P --limpo`: só os cortes e o som, sem zoom e sem legenda, mais o `.srt` |

## Formato e ritmo
- `formato`: `original`, `9:16`, `4:5`, `1:1`, `16:9`, `4k`, `4k-9:16`. `original` mantém a proporção e reduz o lado maior a 1920. O recorte segue o rosto, parado como num tripé, e só anda se a pessoa andar.
- `ritmo`: pausa maior que o limite é encurtada, nunca zerada.

| | corta pausa acima de | deixa no meio | deixa no fim da frase |
|---|---|---|---|
| `calmo` | 0,90 s | 0,45 s | 0,60 s |
| `natural` | 0,42 s | 0,20 s | 0,30 s |
| `rapido` | 0,20 s | 0,07 s | 0,13 s |

- `pausas.12=0.8`: o silêncio depois da frase 12. Use antes da revelação, depois do número forte, na piada. Só existe a pausa que foi gravada.
- `gancho=14` (ou `14:3-9`): leva a frase para a abertura. Escolha a que faz sentido sozinha e deixa uma pergunta. Ela sai do lugar original, então releia o texto.
- `fps=30`: força os quadros por segundo. Sem isso, segue a gravação.

## Legenda
| `legenda.estilo` | Como é | Combina com |
|---|---|---|
| `destaque` | Montserrat forte, a palavra falada acende na cor | reels em geral |
| `caixa` | uma linha, a palavra falada dentro de uma caixa | anúncio, dica rápida |
| `limpa` | Inter, branca, sem cor | depoimento, marca séria, aula |
| `impacto` | uma ou duas palavras enormes | frases curtas, motivacional |
| `nenhuma` | sem legenda (o `.srt` sai mesmo assim) | YouTube |

- `legenda.cor_realce=#1E6BFF` (a cor da marca, quando existe `~/luz-camera-prompt/marca.json`, já entra sozinha), `legenda.cor`, `legenda.tamanho=1.15`, `legenda.maiusculas=sim`, `legenda.pontuacao=sim`.
- `legenda.altura=0.6`: o centro, de 0 (topo) a 1 (base). Sozinha, ela fica abaixo do queixo e acima dos botões do aplicativo.
- `legenda.fonte="caminho/da-marca.ttf"`: confirme que a licença permite vídeo.
- `legenda.destacar=grátis,hoje`: acende só estas palavras, sempre. Poucas.
- Texto: `corrigir P "errado=certo"` vale no vídeo todo; `corrigir P "12:3=Palavra"` vale só ali; `corrigir P "né="` some da legenda e continua no som.

## Zoom
No automático, o tamanho alterna nos cortes (100% e 113%), preso nos olhos: é o que disfarça o pulo da cabeça. Plano longo se aproxima 3% bem devagar.
- `zoom.12=fechado`: muda a frase 12. Valores: `aberto`, `medio`, `fechado` (128%), `aproxima` (fecha devagar durante a frase), `afasta`.
- Guarde `fechado` para a frase mais importante e `aproxima` para a confissão ou a virada. Duas ou três vezes por minuto, no máximo.
- `zoom.forca=0.5` deixa tudo mais discreto; `zoom.modo=nenhum` desliga.
- Gravação em 4K aguenta tudo isso sem perder nitidez. Em 1080p para 9:16 a partir de horizontal, evite `fechado`.
- `zoom.olhar=nao`: deixa de encurtar o corte quando a cabeça vira. Use se a pessoa fala de lado ou gesticula muito com a cabeça.

## Som e cor
- O som já sai sem ronco, com o chiado reduzido, as tomadas igualadas e em −14 LUFS, o volume das redes. `som.limpar=nao` para áudio que já veio tratado. `som.lufs=-16` para podcast.
- `som.musica="arquivo.mp3"`: entra por baixo e abaixa quando há voz. `som.musica_abaixo=22` (mais baixa; o padrão é 18), `som.musica_de=12` (começa no segundo 12).
- `cor.lut="arquivo.cube"`, `cor.exposicao=0.5`, `cor.contraste=1.1`, `cor.saturacao=1.1`. HDR de celular já é convertido sozinho.

## Com as outras skills do pack
Corte primeiro. Depois `video-3-sonoplastia` põe efeitos no `final.mp4`, `video-2-copiar-edicao` copia a cara de uma referência (entregue a ela o `limpo.mp4`) e `video-2-motion-curto` faz as animações.

<!-- rev 49e0cfd8e9 -->
