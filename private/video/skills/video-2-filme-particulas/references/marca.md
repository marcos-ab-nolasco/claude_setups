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

**Como usar no filme:** copie cores, fonte e nome para `kit/filmes/<nome>.config.js`. Uma cor de destaque só; o resto é quase preto e quase branco. Se a cor da marca for escura demais no fundo preto, clareie até ela ler bem e avise.

**Fonte:** Inter já vem no kit (licença livre). Para outra, ponha o arquivo em `kit/fontes/`, declare o `@font-face` em `kit/index.html` e confirme que a licença permite vídeo comercial.

Nunca guarde aqui senha, chave de API ou documento.

<!-- v1.0.0+7eef18857c -->
