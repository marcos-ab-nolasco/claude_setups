# A marca da pessoa (uma vez só, vale para as skills do pack)

O arquivo é `~/luz-camera-prompt/marca.json` (no Windows, `C:\Users\<usuário>\luz-camera-prompt\marca.json`). Se existir, use sem perguntar de novo. Se não existir, faça **estas quatro perguntas em uma mensagem só**:

1. Qual é o nome da marca (ou o seu) e o @ principal?
2. Que cor é a sua? (um código como `#1E6BFF`, um site ou um print já servem)
3. Tem logo em arquivo? (SVG ou PNG com fundo transparente)
4. Como a marca fala: direta, divertida, séria? Alguma palavra proibida?

Depois crie o arquivo e mostre o resumo em uma linha:

```json
{
  "nome": "Estúdio Norte",
  "arroba": "@estudionorte",
  "site": "",
  "cores": { "fundo": "#0B0B0D", "texto": "#F5F2EC", "destaque": "#1E6BFF" },
  "fonte": "Inter",
  "logo": "",
  "tom": "direto, sem gíria",
  "proibido": [],
  "voz": { "tipo": "gratis", "id": "" },
  "formato": "9:16"
}
```

**Como usar no reel:** as cores e a fonte viram a ficha no topo do `filme.js` (`fundo`, `tinta` = `texto`, `acento` = `destaque`). O nome e
a pronúncia vão para o `marca.json` **do kit**, que só cuida da voz. Cor de marca muito viva funciona melhor como acento, ou no fundo
inteiro; no meio-termo, pesa. Tire as fotos e olhe.

**Sem marca definida:** não invente uma. Siga `references/estilo.md`, seção 1, e mostre a direção em uma frase antes de começar.

**Fonte:** Inter, Instrument Serif e Space Grotesk já vêm no kit (licença livre). Para a da marca, ponha o arquivo em `fontes/`, declare no
`index.html` do vídeo e confirme que a licença permite vídeo comercial. A fonte do iPhone (SF Pro) não pode ser usada fora dos
produtos da Apple; a `Fina` do kit tem o desenho mais próximo.

Nunca guarde aqui senha, chave de API ou documento.

<!-- id 5f4384cd48 -->
