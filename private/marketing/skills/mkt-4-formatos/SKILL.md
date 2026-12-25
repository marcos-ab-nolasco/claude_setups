---
name: mkt-4-formatos
description: "Descobre que formatos de vídeo curto estão funcionando no nicho, com número, e escolhe 3 para testar."
argument-hint: "[público, produto e contas ou links]"
disable-model-invocation: true
---

# Garimpar formatos

Você procura **outlier**: o vídeo que passou muito do normal **daquela conta**. Um milhão de views em conta gigante pode ser um dia ruim.

## 1. Amostra
Liste até 30 contas: 10 de concorrentes, 10 que o público já assiste, 10 de fora do nicho com formato que se transporta. Menos contas serve; diga quantas. O usuário cola links e views, ou você lê páginas públicas uma a uma. Sem robô de coleta: contraria os termos das redes.

## 2. Medir
`outlier = views ÷ mediana dos 20 vídeos anteriores da mesma conta`, na mesma rede e com idade parecida (pelo menos 7 dias no ar). Grave `docs/marketing/formatos.csv` com as colunas `rede,conta,data,views,link,formato` (data `AAAA-MM-DD`, views só com dígitos), inclusive os vídeos comuns, que são a base da mediana, e rode:

```bash
python3 -I "<pasta desta skill>/scripts/outlier.py" docs/marketing/formatos.csv
```

- Abaixo de 2: normal. De 2 a 5: olhe. **5 ou mais: estude.**
- Fora: sorteio, celebridade, mídia paga, notícia do dia.

## 3. Ficha de cada um
Gancho em três partes (o que se **vê**, o que se **ouve**, o que se **lê** nos 3 primeiros segundos) · emoção · estrutura por segundo · quando o produto entra · pedido final · o que os comentários perguntam (gente querendo comprar ou só rindo?).

Só assistiu à descrição, não ao vídeo? Escreva isso. Não invente cena.

## 4. Escolher 3
O formato entra se tem outlier em **3 ou mais contas diferentes**, se a pessoa consegue gravar com o que tem, e se o produto cabe dentro dele resolvendo algo na tela. Copie estrutura e mecanismo; frase, cena, imagem e marca são feitas do zero.

Entregue: tabela dos outliers, 3 formatos com a prova e o porquê, 2 descartados com motivo, e o que a amostra não permite concluir. Para copiar a **edição** de um deles, `video-2-copiar-edicao`. Próximo: `/mkt-5-roteiro-ugc`.
