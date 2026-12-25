---
name: motion-curto
description: "Cria vídeos curtos em motion com acabamento de estúdio, sem rosto, no estilo visual que a pessoa quiser: Reels, TikToks, Shorts, anúncios, explicativos e lançamentos. Um objeto que nunca sai de cena vai virando a próxima coisa, com movimento contínuo, passagens que não se repetem, letra pequena e fina, narração com o texto entrando na palavra falada, trilha composta para o vídeo e som em cada movimento. Traz um motor próprio em código (molas, passagens, letras, objeto em 3D, som), um filme de exemplo completo, método de roteiro e de gancho e um manual de vlog e YouTube longo. Use sempre que pedirem vídeo em motion, reels, tiktok, shorts, vídeo animado ou explicativo, motion graphics, texto animado, legenda animada, gancho, roteiro de vídeo curto, lote de vídeos para postar ou ajuda para editar vlog, mesmo sem dizer 'motion'."
argument-hint: "[o assunto do vídeo e, se tiver, a marca ou uma referência de estilo]"
---

# Reels em motion

Vídeo vertical de 10 a 40 s, 1080 × 1920, 60 quadros por segundo, com voz, trilha e efeitos.

O que faz um motion parecer caro são quatro coisas: **movimento contínuo**, **imagem limpa**, **passagens diferentes, sem
repetir nenhuma**, e **letra pequena e fina**. O kit dá as peças para isso. A direção é sua: aqui não existe um visual
pronto para reaproveitar. Cada vídeo nasce do assunto e do estilo da pessoa, e dois vídeos seguidos não podem parecer o
mesmo com outra cor.

**Leia antes de criar**, nesta ordem: `references/movimento.md`, `references/passagens.md`, `references/estilo.md`. Abra e
olhe `references/exemplo.jpg`, o filme de exemplo em quadros. As funções estão em `references/motor.md`; roteiro e gancho,
em `references/roteiro.md`; som, em `references/som.md`. Para vlog ou YouTube longo, `references/vlog.md` (aí o kit não se
aplica).

## Primeira vez
1. **Marca:** leia `~/luz-camera-prompt/marca.json`; se não existir, siga `references/marca.md` (quatro perguntas, uma vez só).
2. **Cópia do kit:** copie a pasta `kit/` inteira para `~/luz-camera-prompt/reels/`. Nunca trabalhe na pasta da skill.
3. Dentro da cópia: `python3 reels.py instalar`. Leva segundos. Se faltar Node ou ffmpeg, ele diz o que fazer; resolva e
   rode de novo. No Windows, o comando é `py` no lugar de `python3`, aqui e em todos os outros.
   - Sem Python no computador? É grátis; instale com o OK da pessoa. Windows: `winget install -e --id Python.Python.3.12`
     (depois, feche e abra o Claude). Mac: `xcode-select --install` abre uma janela; ela clica em Instalar. Ubuntu e
     Debian: `sudo apt install python3 python3-venv`.
4. Teste: `python3 reels.py narrar exemplo` e `python3 reels.py render exemplo --rapido` → `videos/exemplo/exemplo.mp4`.

## Fazer um vídeo
Os comandos rodam na cópia do kit. `python3 reels.py`, sem nada, mostra a ajuda.

1. **Direção, antes de qualquer código.** Escreva e mostre à pessoa, em poucas linhas:
   - **Estilo:** de onde vem (a marca dela, um vídeo ou site de que ela gosta, ou o próprio assunto) e o que isso decide:
     fundo, tinta, um acento, fonte, traço. Sem marca nem referência, peça uma; se ela não tiver, proponha duas direções
     bem diferentes em uma frase cada.
   - **Fio condutor:** o objeto que está no quadro 0 e ainda está lá no último. Sai do assunto: um grão de café, uma linha,
     uma chave, uma gota, um cartão, a letra do logo.
   - **Tabela de estados:** uma linha por frase, com o que a frase diz, o que o objeto vira e **por qual passagem**
     (`references/passagens.md`). Leia a coluna das passagens de cima a baixo: se alguma aparece duas vezes, troque.
2. **Roteiro:** `python3 reels.py novo <nome>` cria `videos/<nome>/`. Escreva o `roteiro.txt`, uma frase por linha.
   Mostre o texto antes de gerar a voz: voz paga custa crédito.
3. **Voz:**
   - Melhor: a voz da própria pessoa, gravada no celular num lugar quieto, ou uma voz paga (ElevenLabs) **numa tomada só**.
     `python3 reels.py texto <nome>` dá o texto exato. Depois, `python3 reels.py narrar <nome> arquivo.mp3`. Na primeira vez
     com um áudio pronto, ele instala a transcrição (cerca de 2 GB): avise antes.
   - Para ensaiar sem gastar: `python3 reels.py narrar <nome>` (voz grátis, pela internet).
   - Sem narração, só texto e música: `semVoz([...])` na primeira linha do `filme.js` (`references/motor.md`).
4. **Filme:** reescreva `videos/<nome>/filme.js` inteiro. O modelo que vem nele mostra a estrutura (quando, o que, como se
   move, como soa); a ideia, o objeto e as passagens têm que ser do vídeo da pessoa. Todo tempo importante sai da voz:
   `fala(2, "gráfico")`. Faça um estado por vez e olhe antes de seguir.
5. **Conferir com os olhos:** `python3 reels.py fotos <nome> "0,0.5,1.2,2"` → `videos/<nome>/fotos.jpg`, com a área segura
   desenhada. **Abra a imagem.** Olhe também o meio de cada passagem, com quadros a cada 0,1 s: é ali que aparece o defeito.
6. **Conferir com números:** `python3 reels.py fluidez <nome>` aponta trecho parado e tranco. Corrija até dar
   "nada parado" e "nenhum tranco".
7. **Render:** `--rapido` para a pessoa ver o ritmo; aprovado, `python3 reels.py render <nome>`, com 60 quadros e borrão de
   movimento de verdade. Cerca de 3 minutos para 18 s num Mac novo; em computador simples, bem mais: rode em segundo
   plano. Sai `videos/<nome>/<nome>.mp4`, já mixado em −14 LUFS e conferido.

## Lista antes de entregar
- O quadro 0 já é bonito e já está em movimento. Serve de capa.
- O fio condutor está em todos os quadros. Nada aparece do nada, nada some em fade.
- Nenhuma passagem se repete. Nenhuma entrada de texto se repete em frases vizinhas.
- A forma fica reconhecível **na** palavra: a passagem começa antes, para chegar junto.
- Com o som desligado, dá para entender o assunto.
- Um objeto por vez, com ar em volta. Texto nunca em cima do desenho, nada importante fora da área segura.
- Uma família de fonte, peso fino, uma cor de acento. Nenhum item da lista "cara de modelo pronto" (`references/estilo.md`).
- Cada som nasce de um movimento que se vê.
- Dado, estudo ou promessa de saúde e dinheiro: confirme a fonte com a pessoa. Não invente número.

Entregue o mp4 e diga, em uma linha, o que mudar primeiro se ela quiser outra versão.

## Lotes (vários vídeos)
- Escreva todos os roteiros e leia os ganchos lado a lado.
- Faça a coluna de fio condutor e passagens **de todos** antes de programar: objetos diferentes, passagens em ordem diferente.
  O que se repete entre eles é a marca (cor, fonte, voz), não a ideia.
- Confira as fotos de todos antes de renderizar qualquer um. Renderize um de cada vez, em segundo plano.

<!-- id d2592b8afd -->
