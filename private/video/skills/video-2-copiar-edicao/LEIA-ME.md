# video-2-copiar-edicao

Você manda um vídeo de referência e o seu vídeo gravado. O Claude estuda a referência quadro a quadro (cortes, zoom,
legenda, fonte, cor, transições, efeitos, música, volume), monta o seu igual e confere com números o que ficou igual e
o que ficou diferente.

## Como pedir
> Edita esse meu vídeo `meu-video.mov` igual a esse aqui: `referencia.mp4`

> Clona o estilo desse vídeo nos 30 primeiros segundos do meu `bruto.mov`.

> Quero a legenda e a cor iguais às desse vídeo, o resto pode ficar simples.

> Só analisa esse vídeo e me explica como ele foi editado.

Depois é só pedir ajuste em português normal: "a legenda mais pra baixo", "o zoom mais rápido", "tira a música".

## Para sair parecido
- **Material equivalente:** se a referência mostra prints, fotos ou telas no meio, mande os seus. Sem material, o Claude
  avisa o que vai ficar de fora.
- **Mesmo formato:** clonar um vídeo de fala num vídeo de fala funciona muito melhor que clonar uma viagem numa fala.
- **Comece curto:** 10 a 30 segundos pra acertar o estilo, depois o vídeo inteiro.
- **Música:** mande a que você tem direito de usar. Sem música, o vídeo sai sem e você coloca no app depois.

## O que ela não faz
- **Motion puro** (100% animado, sem gravação): ela mede o estilo e entrega a ficha, mas não anima. Pra isso use
  `video-2-motion-curto` ou `video-2-filme-particulas` com a ficha na mão.
- **Inventar imagens:** ela monta com o que você manda.
- **Copiar a obra:** ela copia a **edição**, não o conteúdo. Marca d'água, @, logos e o texto da referência ficam de fora.

## Problemas comuns
| Aconteceu | O que fazer |
|---|---|
| Mac: janela "Ferramentas de linha de comando" | Clique em Instalar, espere e peça pro Claude rodar o instalador de novo |
| Link não baixa | Salve o vídeo no celular, mande pro computador e passe o arquivo |
| Demora muito | Normal na primeira vez (baixa os modelos). Depois, um clone de 15 s leva ~3 a 4 min num Mac com chip Apple e ~6 a 8 min num PC sem placa NVIDIA |
| Windows: "a execução de scripts foi desabilitada" | Peça pro Claude rodar com `powershell -ExecutionPolicy Bypass -File setup.ps1` |
| Windows: o Python instalou mas "não aparece" | Feche e abra o Claude e peça pra rodar o instalador de novo |
