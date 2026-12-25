---
name: remixar-som
description: "Remixa qualquer som: música (com ou sem voz), instrumental, fala, áudio de WhatsApp, efeito ou barulho solto, em áudio ou vídeo. Ouve o material (andamento, mesmo quando varia, compasso de 3 ou 4, tom, acorde de cada compasso, frases de voz, pedaços do som), separa voz, bateria e baixo, monta um arranjo em partes (intro, subida, drop, respiro, final) no estilo pedido (trap, phonk, funk, house, techno, hardstyle, drum and bass, reggaeton, lofi, synthwave, disco, ambiente, trailer, lento com eco, acelerado, ou um estilo próprio), sintetiza bateria, baixo e acordes no tom da música, picota a voz e a usa como refrão, mixa com volume de lançamento e devolve o remix em wav e mp3 (ou mp4 com o vídeo cortado no ritmo), os canais separados e um arquivo com cada batida para sincronizar vídeo. Use sempre que pedirem remix, remixar, versão funk/phonk/trap/lofi de algo, transformar uma fala ou um meme em música, 'slowed + reverb', 'sped up', nightcore, beat com a minha voz, trilha a partir de um som, ou deixar um áudio 'mais épico' — mesmo sem dizer 'remix'."
---

# Remix

Você recebe **um som** (arquivo de áudio ou vídeo, ou link) e **um estilo** e devolve o remix pronto, com números provando
que está no tempo, no tom e no volume certo. Três etapas: **ouvir → planejar → tocar e conferir**.

Todos os comandos usam o Python da skill e são iguais no Mac, no Windows e no Linux:
- `PY` = `<pasta desta skill>/.venv/bin/python` (Mac/Linux) ou `<pasta desta skill>/.venv/Scripts/python.exe` (Windows)
- `S` = `<pasta desta skill>/scripts`
Se `.venv` não existir, a skill ainda não foi instalada: siga `INSTALAR.md` (3–10 min na primeira vez; avise o usuário) e continue.
No Windows, use caminhos entre aspas e barras normais (`"D:/audios/musica.mp3"`).

Fale com o usuário em linguagem simples: ele quer ouvir, não ler JSON. Entregue o arquivo de som, conte em uma linha o que
fez e pergunte o que mudar.

## Direitos (diga uma vez, sem sermão)
Remixar música, voz ou vídeo de outra pessoa não dá direito de publicar com fins comerciais: para postar e monetizar, o
usuário precisa ser dono do material ou ter licença. Tudo o que a skill põe de novo (a bateria e o 808 gravados da
pasta `sons/`, todos de domínio público, e o que ela sintetiza) é dele para usar como quiser, sem dar crédito. Se o pedido é imitar a voz de uma pessoa real dizendo algo que ela não disse, não faça.

## 1. Ouvir
Pasta de trabalho: se o usuário não tiver uma, crie `~/Music/remix/<nome>/` (Windows: `~/Music/remix/<nome>/`).
```
$PY $S/analisar.py "<arquivo>" --saida "<pasta>"
```
- Aceita mp3, wav, m4a, ogg (áudio de WhatsApp), aiff, flac, mp4, mov. Por link: baixe antes (`yt-dlp` se o usuário tiver,
  ou peça o arquivo).
- Trecho de um arquivo longo: `--de 30 --ate 95` (segundos).
- Escreve `analise.json`, `RESUMO.md` (leia este), `mapa.png` (forma de onda por faixa com os compassos) e, em música,
  `teste_batida.wav`: a música com um estalo em cada tempo. **Em música, ouça (ou peça para o usuário ouvir) os primeiros
  segundos do teste_batida.** Se o estalo não cai na batida, rode de novo com `--bpm N` e `--tempo1 SEG` (o segundo de um
  tempo forte), e `--compasso 3` se for valsa.
- Batida achada na metade do tempo (comum em trap e em música com bateria em meio tempo) é dobrada sozinha, com aviso.
  Se o dobro estiver errado, `--bpm` com o valor certo manda.
- O acorde de cada compasso vem das notas da harmonia com a nota do baixo original pesando na raiz. Se a música troca de
  acorde no meio do compasso, a tabela do RESUMO mostra os dois (`B/D#m`), e baixo e acordes novos trocam junto.
- Ele decide sozinho se é **música**, **fala** ou **som solto**; force com `--tipo` se errar (ex.: fala com música de fundo
  baixa pode vir como música: `--tipo fala`).
- A primeira separação de voz demora (1–4 min por música no computador comum); depois fica guardada na pasta.

## 2. Planejar
```
$PY $S/remixar.py "<pasta>" --estilo trap --duracao 60 --so-plano
```
Escreve `<pasta>/plano.json` (e cada remix guarda o plano que tocou na pasta dele): andamento, tom e as partes, cada uma com quantos compassos dura, de que compasso do original vem e
quais camadas tocam (0 a 1). Leia `references/estilos.md` para escolher o estilo e para editar o plano. Ajustes comuns:
- **Mais curto ou mais longo:** `--duracao` em segundos. O plano escolhe a forma mais perto, em blocos de 4 e 8
  compassos como numa música de verdade (intro, subida, drop, respiro, drop, final); a duração final pode passar um pouco.
- **Outro andamento:** `--bpm 140`. Sem isso, ele escolhe dentro da faixa do estilo o mais perto do original (ou o dobro,
  ou a metade), para esticar o mínimo a voz.
- **Mudar o tom:** `--transpor -2` (semitons).
- **Trocar o que toca em cada parte:** edite `camadas` no plano (ex.: tirar a voz do primeiro drop, deixar o respiro só com
  acordes). Camadas: `bumbo caixa palma chimbal aberto perc baixo acordes lead textura voz gancho harmonia
  bateria_original baixo_original`.
- **Efeitos de transição** (`efeitos` de cada parte): `impacto` no começo, `subida` (ruído que sobe), `rufo` (caixa que
  acelera), `gago` (a voz gaguejando antes do drop), `vacuo` (tudo abafa e some meio tempo antes do drop), `fita` (a fita
  freia no fim da parte), `filtro: [de, até]` em Hz (abre ou fecha o som ao longo da parte).
- **Gancho:** `gancho: [de, até]` em segundos do original: o pedaço de voz que vira refrão picotado no drop. Ele escolhe uma
  frase curta e forte; troque se o usuário quiser outra palavra (veja as frases no `RESUMO.md`).

Se o usuário só disse o estilo, não pergunte nada: toque direto (passo 3 sem `--so-plano`) e ajuste depois de ele ouvir.

## 3. Tocar e conferir
```
$PY $S/remixar.py "<pasta>" --plano "<pasta>/plano.json"        # ou direto: --estilo phonk --duracao 45
```
Sai em `<pasta>/remix/`:
- `remix.wav` (24 bits, para editar) e `remix.mp3`, ou `remix.mp4` se o original tinha vídeo: a imagem segue o som, cada
  trecho vem do mesmo ponto do original que o áudio (o picote da voz picota a imagem junto). Sem vídeo: `--sem-video`.
- `canais/`: cada grupo separado (bumbo, baixo, voz…), para mexer num editor.
- `batidas.json` e `batidas.js` (`window.BATIDAS`): andamento, segundos de cada compasso, bumbo, caixa, palma, voz,
  impactos, subidas e partes. Use para cortar vídeo na batida (HyperFrames, Remotion, After Effects, CapCut por marcadores).
- `RELATORIO.md`: volume total e por parte, pico, graves e agudos, o ajuste de tom que a mixagem fez e o volume de cada
  parte num alto-falante de celular (sem graves), avisos.

A mixagem se corrige sozinha antes do limitador: mede os drops e leva graves, médios e agudos para a curva de música
mixada de verdade (média de pop, eletrônica, rock e hip-hop), com o jeito de cada estilo (`curva` em `references/estilos.md`:
trap e funk com mais grave, lofi abafado). Sem isso, as baterias tendiam a sair com muito grave e pouco brilho, e a
fala virava um remix embolado.

**Os instrumentos são gravados** (pasta `sons/`, 111 sons, todos CC0, créditos em `sons/CREDITOS.md`): uma TR-808 de
verdade, baterias acústicas gravadas com microfone perto e de sala, palmas, chimbais, congas, tímpano, gongo, prato de
orquestra crescendo para as subidas e um piano de armário. Cada estilo escolhe o seu kit (`kit` em
`references/estilos.md`): trap e funk na 808, house no bumbo de pista, lofi numa bateria soul abafada, trailer em bumbo
de orquestra e tímpano. Cada golpe se reveza entre várias batidas gravadas, para não soar repetido. O 808 e o piano
tocam na nota certa como num sampler (o 808 desliza entre as notas). Ficam sintetizados só os sons que não existem
gravados: baixos reese, ácido e de serra, tapetes, a parede do hardstyle e o bumbo distorcido afinado dele. Sem a
pasta `sons/`, tudo volta a ser sintetizado e o remix sai do mesmo jeito.

**Conferir antes de entregar** (não diga "pronto" sem isto):
1. Pico ≤ -1 dB no wav e no mp3/mp4; volume dos drops perto do alvo do estilo (`references/estilos.md`); o total fica 1 a 3 LUFS abaixo, porque intro e respiro são mais baixos.
2. Drop mais alto que intro e respiro (5 a 8 LUFS de diferença); a tabela do relatório mostra. No alto-falante do
   celular (a linha do relatório) o drop também precisa crescer pelo menos 3 LU, senão o peso está todo no grave: o
   relatório avisa e diz o que subir.
3. Avisos do relatório (trecho muito esticado, pulso fraco, tom incerto) resolvidos ou contados ao usuário.
4. Os números dizem se está alto, limpo e no tempo; **se ficou bom, só o ouvido diz.** Entregue e peça para o usuário ouvir
   de fone e no alto-falante do celular: a entrada de cada drop, a voz por cima da batida e o fim. Mudanças que ele pedir
   viram edições no `plano.json` e um novo passo 3 (rápido: a análise fica guardada).

## Como cada material vira remix
- **Música com voz:** a voz original esticada para o novo andamento e tratada no estilo (dobrada uma oitava abaixo, com
  distorção, picotada…), a harmonia original por baixo, bateria e baixo novos no tom, e um gancho picotado no drop.
- **Instrumental:** igual, sem voz; o gancho vira um pedaço do instrumento.
- **Fala ou áudio de WhatsApp:** cada frase entra no tempo 1 de um compasso, a mais forte vira o refrão; acordes e baixo
  seguem uma progressão do estilo no tom aproximado da voz. Em estilo sem acordes (funk, phonk), intro e respiro ganham um
  tapete por baixo da fala, para não ficarem só com a voz seca.
- **Som solto** (um "plim", uma porta, um latido): o som vira instrumento. O mais grave vira bumbo, o mais agudo vira
  chimbal, o que tem nota vira melodia tocando os acordes, o mais longo vira textura esticada.
- **Lento com eco / acelerado:** a música inteira mais lenta ou mais rápida com o tom indo junto (como fita), com sala.

## Limites
- Andamento que varia muito (música ao vivo, rubato): a grade acompanha, mas confira o `teste_batida.wav`.
- Compassos de 5, 7 ou 6/8 não são reconhecidos: use `--compasso 3` ou `4` o mais perto e confira.
- A separação de voz deixa um pouco da música quando a mixagem original é muito densa; o estilo `monstro` esconde isso.
- Sem o Demucs (instalação `--leve`), voz e música não se separam: o remix usa o som inteiro.

<!-- v1.0.0+43a90a8143 -->
