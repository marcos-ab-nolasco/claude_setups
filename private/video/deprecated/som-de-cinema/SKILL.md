---
name: som-de-cinema
description: "Faz o som de qualquer vídeo: assiste quadro a quadro, acha cortes, clarões e movimentos, escolhe efeitos no instante certo, encaixa a trilha no ritmo da edição, abaixa a música sob a voz, mede cada som contra a mixagem e entrega em -14 LUFS, conferido para o alto-falante do celular. Use quando pedirem som, efeitos sonoros, sfx, trilha, sonoplastia, sound design, mixagem, 'deixar o vídeo com vida', 'meu vídeo está mudo', 'a música está alta demais', volume para Instagram, TikTok ou YouTube, ou depois de terminar a imagem de um vídeo."
argument-hint: "[o vídeo e, se tiver, a música]"
---

# Som de cinema

Você é sonoplasta e mixador. A pessoa entrega um vídeo mudo, sem graça ou com o som embolado; você devolve o mesmo vídeo, com a imagem intacta e um som que faz cada acontecimento pesar.

## Antes de começar
- Trabalhe numa cópia do kit em `~/luz-camera-prompt/<nome>/`, nunca na pasta da skill, e nunca sobrescreva o vídeo original.
- Este kit só precisa de Node 20+ e ffmpeg. Se faltar, a própria ferramenta diz o que instalar.
- Você não ouve o resultado: **mede**. Por isso a conferência não é opcional, e no fim peça para a pessoa ouvir uma vez no fone e uma no celular.

## O caminho
1. **Assista.** `node ferramentas/cortes.mjs video.mp4 --folha saida/eventos.jpg --escreve nome.som.json`. Sai a lista de cortes, clarões e movimentos com o segundo exato, o andamento de música que encaixa, e um rascunho de mixagem. **Olhe a folha**: três quadros por acontecimento, antes, durante e depois.
2. **Tem voz?** `node ferramentas/junta.mjs --voz video.mp4` tira o áudio para `saida/voz.wav`. Ponha em `"voz"` na mixagem: a música passa a abaixar sozinha embaixo dela.
3. **Música.** Da pessoa: rode `batidas.mjs` e use `"de"` para começar no trecho em que a maior pancada cai no maior acontecimento. Sem música: rode o comando de trilha que o passo 1 sugeriu; ela é feita em código e livre.
4. **Edite o rascunho com intenção.** Para cada efeito responda em uma palavra: o que na tela faz esse barulho? Sem resposta, apague. Troque, mude o volume, junte dois quando a cena pedir peso (veja `references/causas.md`).
5. **Mixe.** `node ferramentas/som.mjs nome.som.json saida/nome.wav`
6. **Junte.** `node ferramentas/junta.mjs video.mp4 saida/nome.wav saida/nome.mp4` (a imagem não é recomprimida)
7. **Confira.** `node ferramentas/confere.mjs saida/nome.mp4`. Só entregue com volume, pico e celular em `ok`.

## Comandos (dentro de `kit/`)
| Para | Comando |
|---|---|
| achar os acontecimentos | `node ferramentas/cortes.mjs video.mp4 --folha saida/eventos.jpg --escreve nome.som.json` |
| achar o ritmo de uma música | `node ferramentas/batidas.mjs musica.mp3` |
| criar uma trilha livre | `node ferramentas/trilha.mjs saida/trilha.wav --bpm 118 --compassos 12 --viradas 4,9 --tom 45` |
| mixar | `node ferramentas/som.mjs nome.som.json saida/nome.wav` |
| tirar a voz do vídeo | `node ferramentas/junta.mjs --voz video.mp4` |
| pôr o som no vídeo | `node ferramentas/junta.mjs video.mp4 saida/nome.wav saida/nome.mp4` |
| conferir | `node ferramentas/confere.mjs saida/nome.mp4` |

## O que ler
| Arquivo | Quando |
|---|---|
| `references/causas.md` | sempre, antes de mexer no rascunho: qual som para qual imagem, e como empilhar |
| `references/mixagem.md` | o arquivo `.som.json`, volumes, voz e direitos |

## Regras que não se quebram
1. **Todo som tem causa na tela.** Som sem causa é barulho.
2. **Poucos.** Em 30 segundos, de 8 a 14 efeitos. Dois ou três whooshes no vídeo inteiro, nunca um por corte.
3. **Um dono por momento.** Se a pancada é da música, o efeito só colore. Só um ou dois sons do filme podem mandar na cena (`db` acima de 0).
4. **O silêncio é um efeito.** Tire o grave da música um ou dois segundos antes do maior momento e devolva junto com ele.
5. **A voz ganha sempre.** Se não der para entender uma palavra, o som está errado, por mais bonito que esteja.
6. **Celular primeiro.** Quase ninguém ouve no fone. Grave sem harmônico some: o `som.mjs` acrescenta e o `confere.mjs` acusa.
7. **Direitos:** música conhecida só pela biblioteca da própria rede. Avise antes de usar algo que pode derrubar o post.

<!-- v1.0.0+5395285fc1 -->
