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

**Como usar no produto:** a cor de destaque vira a cor de uma peça só (a tampa, o rótulo, a tela), e o resto fica em metal, preto ou branco. No modelo, passe a cor direto: `faz(cor='#1E6BFF')`. Cor muito saturada acende demais em metal e plástico: se estourar, escureça uns 20%.

**Logo e arte:** peça em PNG com fundo transparente, 2000 px ou mais no lado maior. Plana, entra com `arte_na_face`; em volta de um corpo redondo, com `rotulo`.

**Fonte:** Inter já vem no kit, com licença livre. Para outra, ponha o arquivo `.ttf` ou `.otf` em `kit/fontes/` e use `texto(..., letra='NomeDoArquivo')`, depois de confirmar que a licença permite uso comercial.

Nunca guarde aqui senha, chave de API ou documento.

<!-- v1.0.0+e3b62d0cb0 -->
