# Estilo: o visual é da pessoa

## Sumário
1. De onde vem o estilo
2. Ler uma referência
3. A ficha do vídeo
4. Letra
5. Composição e área segura
6. Cor
7. Material da pessoa
8. Cara de modelo pronto: o que denuncia

## 1. De onde vem o estilo
Nesta ordem:
1. **A marca dela:** `marca.json`, o site, o perfil. Cor e fonte são dela; não troque por gosto.
2. **Uma referência de que ela gosta:** vídeo, site, capa de disco, embalagem, revista. Pegue as decisões, não as imagens: o
   vídeo tem que ser outro.
3. **O assunto:** café pede uma coisa, contabilidade pede outra. Pense no mundo físico do tema (papel de recibo, quadro de
   giz, painel de avião, azulejo, caderno de campo) e tire dali a cor, o traço e a textura.

Nunca comece pelo visual do filme de exemplo. Ele é claro, com um ponto vermelho, porque o assunto dele era um ponto.

## 2. Ler uma referência
Veja os quadros, um a cada segundo, e responda em uma palavra cada:
- **Fundo:** claro, escuro, cor cheia, foto? Liso ou com matéria (papel, grão)?
- **Cores:** quantas de verdade? Qual aparece em menos de 10% da tela e chama o olho?
- **Letra:** com ou sem serifa? Peso? Que fração da largura uma frase ocupa? Maiúscula ou minúscula?
- **Forma:** linha, área cheia, foto, objeto em 3D? Canto vivo ou redondo? Espessura do traço?
- **Profundidade:** chapado, sombra suave, camadas, luz de estúdio?
- **Movimento:** quanto tempo entre uma novidade e outra? Corta ou transforma? Assenta liso ou com quique?

Se a skill `video-2-copiar-edicao` estiver instalada e a referência for um vídeo, ela mede corte, zoom e cor com números.

## 3. A ficha do vídeo
Tudo o que é aparência mora numa constante só, no topo do `filme.js`. Trocar a ficha troca o vídeo inteiro, sem tocar no
movimento:
```js
const TOM = { fundo: "#EFE7D8", tinta: "#2B1D14", acento: "#C2542D", fonte: "Serifa", peso: 400, entre: -.012, traco: 1.2, canto: 0 };
```
Para dar a ideia do alcance, seis direções que saem do mesmo motor. **Não são modelos para sortear:**

| Direção | Fundo e tinta | Letra | Forma |
|---|---|---|---|
| Técnica e clara | quase branco, quase preto, 1 acento vivo | sem serifa, 330 | traço fino, sombra leve |
| Editorial escura | preto quente, creme | serifa, grande só na palavra-chave | foto recortada, muito ar |
| Papel | creme, verde ou vinho escuro | serifa de texto | área cheia, borda levemente irregular |
| Cor cheia | a cor da marca no fundo inteiro, uma segunda cor gritando | geométrica, 300 a 500 | canto vivo, traço grosso |
| Planta técnica | azul profundo, linha clara | monoespaçada pequena | só contorno, cotas, setas retas |
| Objeto | estúdio neutro | quase nenhuma | objeto em 3D com luz que anda |

## 4. Letra
Pequena e fina é o que mais separa o caro do amador.
- **Frase:** 52 a 64 px em 1080 de largura, peso 300 a 360, espaçamento −.02. Uma linha; duas, no máximo.
- **Número que é a notícia:** 110 a 180 px, peso 200 a 250. O resto da tela abre espaço para ele.
- **Rótulo:** 26 a 34 px, a 50% de opacidade.
- **Uma família só** por vídeo. Duas, apenas quando a segunda é da marca.
- Frase normal, como se escreve: sem caixa alta, sem contorno, sem fundo, sem emoji.
- **Contraste dentro da frase:** deixe a palavra que importa acesa e as outras apagadas (`forte: ["palavra"]`), em vez de
  aumentar, colorir ou pôr em negrito.
- **Tamanho no celular:** olhe a folha de fotos com a miniatura do tamanho de um dedo. Se não der para ler, encurte a frase
  antes de aumentar a letra.
- **Fontes do kit:** `Fina` (Inter no corte de título, o desenho mais próximo da letra da Apple que se pode distribuir),
  `Serifa` (Instrument Serif) e `Grotesca` (Space Grotesk 300). Para a fonte da marca, ponha o arquivo em `fontes/`,
  declare no `index.html` do vídeo e em `FILME.fontes`. Confirme que a licença permite vídeo comercial.

## 5. Composição e área segura
- 1080 × 1920. **Área segura: y de 250 a 1500 e x de 90 a 940.** Em cima ficam as abas do aplicativo; embaixo, a descrição; à
  direita, os botões. `python3 reels.py fotos` desenha a moldura.
- **Um objeto por vez**, entre 40 e 60% da largura, com o centro perto de (540, 790). A frase, perto de y = 1346.
- O vazio faz parte. Se a tela parece pobre, o problema costuma ser o objeto, não a falta de enfeite.
- Texto nunca passa por cima do desenho. Se um precisa do lugar do outro, um dos dois sai andando antes.
- Alinhe pelo objeto: um rótulo encosta no que ele descreve, à esquerda dele, não no meio da tela.

## 6. Cor
- Um fundo, uma tinta, um acento. O acento fica no fio condutor e ocupa menos de 10% da tela: é o que guia o olho.
- A troca de fundo é um acontecimento. Uma ou duas por vídeo, sempre por uma passagem, nunca por fade.
- Preto puro e branco puro cansam: `#0B0B0C` e `#F5F5F3` ficam melhores.
- `mistura(a, b, u)` passa pelo meio sem ficar sujo. Degradê só para dar luz (fundo 3 a 5% mais escuro nas bordas).

## 7. Material da pessoa
- **Logo e ícone:** peça o SVG. `contorno("M…")` transforma o caminho em forma que se move. O logo pode ser o fio condutor.
- **Print de aplicativo ou site:** `await carrega("assets/tela.png")` e `foto()` ou `celular()`. Recorte o pedaço que importa; tela
  cheia de texto em miniatura não se lê.
- **Foto de produto:** sem fundo (PNG) ela entra na cena como objeto. Para frasco, lata, copo ou vela, `torno()` faz o volume
  girar com o rótulo dela.
- Nada de interface inventada com a marca de outra empresa.

## 8. Cara de modelo pronto: o que denuncia
Se aparecer um destes, refaça:
- Degradê roxo com azul, brilho neon, vidro fosco sobre manchas coloridas.
- Cartão com ícone em cima, título no meio e texto embaixo. Três cartões lado a lado.
- Emoji, confete, foguete, lâmpada, engrenagem, cérebro com circuitos, aperto de mãos.
- Tudo centralizado subindo 20 px com fade. A mesma entrada em todas as frases.
- Partículas soltas, linhas de rede, grade em perspectiva, estrelas ao fundo.
- Título enorme em caixa alta, com contorno. Palavra-chave dentro de uma caixinha colorida.
- Barra de progresso no topo, setas pulando, círculos pulsando em volta de botão.
- Câmera que treme, zoom em todo corte, flash branco.
- Legenda genérica que serviria para qualquer marca. Teste: troque o assunto do vídeo. Se a imagem continuar servindo, ela
  não está dizendo nada.

<!-- build 707bb9b6b8 -->
