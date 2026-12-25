# Distribuição orgânica

Leva um produto digital a mais gente sem pagar anúncio no começo: posta em volume para aprender rápido, testa ganchos, repete o que passou do normal, leva a mesma peça a todas as redes, vende para empresa por mensagem e só depois libera anúncio pago.

Serve para qualquer produto digital: app, SaaS, curso, comunidade ou ferramenta.

## Checklist: o que você precisa antes de começar
- [ ] Uma frase sobre o produto: o que é, para quem e o que a pessoa ganha
- [ ] Um link por rede (ou UTM), para saber de onde veio cada visita
- [ ] As contas que você já tem e quantos seguidores cada uma tem
- [ ] De 20 a 30 perfis de referência, do seu nicho e de fora dele
- [ ] O estilo da marca: cores, fonte, filtro, legenda e tom de voz
- [ ] Os números de hoje: visitas, cadastros, quem usou e quem pagou
- [ ] Se vende para empresa: quem compra e por qual canal

Não precisa de API paga nem de programa novo. O script opcional roda com Python 3, sem dependências.

## Como usar
1. Peça ao Claude (ou ao Codex): "quero fazer a distribuição do meu produto". A skill começa pelas 7 perguntas.
2. Receba a ficha dos canais, a pauta da semana e o modelo do relatório de segunda.
3. Toda segunda, exporte os posts numa planilha (modelo em `references/papeis-e-semana.md`) e rode:

```bash
python3 -I scripts/acima_do_normal.py posts.csv
```

4. Veja uma primeira semana completa em `examples/semana-1-exemplo.md`.

## Conta nova? Aqueça antes de postar
Antes do primeiro post, a conta passa de 3 a 5 dias sendo usada por uma pessoa, de 20 a 30 minutos por dia: assistir, curtir, salvar, comentar e seguir perfis do assunto. Depois, 1 post no primeiro dia, 2 no segundo e 3 no terceiro.

O guia completo está em [`references/aquecimento.md`](references/aquecimento.md):
- **Antes de aquecer:** nome igual em todas as redes, foto, bio de uma linha, link, conta profissional e verificação em duas etapas.
- **Checklist dia a dia** para Instagram, TikTok, YouTube Shorts e LinkedIn.
- **Sinais de que a conta está pronta:** o feed já mostra o seu assunto, quem não segue já vê seus posts e nenhum aviso de bloqueio apareceu.
- **Se o alcance travar:** o que olhar e o que fazer em cada caso.
- **O que nunca fazer:** comprar seguidores, grupo de troca de curtidas ou robô para seguir e deixar de seguir.

## O que tem aqui
```
distribuicao-organica/
├── SKILL.md                      o fluxo e as 12 regras
├── references/
│   ├── entrevista.md             as 7 perguntas e o que fazer com cada resposta
│   ├── metodo.md                 cada regra com o porquê, o como e o erro comum
│   ├── papeis-e-semana.md        pesquisador, redator, social media, atendimento e analista
│   ├── aquecimento.md            conta nova: preparo, checklist por rede, sinais e alcance travado
│   └── fichas-de-canal.md        a ficha de cada canal e as mensagens para empresa
├── scripts/acima_do_normal.py    acha os posts que passaram de 2x o normal
└── examples/
    ├── semana-1-exemplo.md       teste com um produto fictício
    └── posts-exemplo.csv         planilha de exemplo para o script
```

## O que a skill não faz
Não cria pessoas falsas fingindo ser clientes, não publica como robô, não pede senha e não manda mensagem em massa sem base legal. Quem aprova e publica é sempre uma pessoa.

## Licença
Criado por **Jaqueline Amaro**.
Pode usar de graça no seu negócio, nos seus projetos (inclusive comerciais) e com seus clientes, com crédito à autora.
Só não pode vender a skill, cobrar acesso a ela ou colocá-la dentro de curso ou produto pago sem autorização. Detalhes em [LICENSE.md](LICENSE.md).
