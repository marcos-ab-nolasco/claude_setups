# Teste: primeira semana de um produto fictício

> Produto inventado para mostrar a skill funcionando. Nomes, perfis e números são de exemplo.

## 1. Respostas da entrevista
| Pergunta | Resposta |
|---|---|
| Produto | **Lumi Finanças**, app que mostra ao MEI quanto sobrou no mês, sem planilha. Ganho: saber o lucro de verdade em 10 segundos |
| Links | `lumi.app/ig`, `/tt`, `/yt`, `/in`, `/msg` |
| Contas | Instagram da marca (1.200 seguidores), LinkedIn das 2 fundadoras (3.000 e 800), TikTok e YouTube ainda não existem |
| Referências | 22 perfis: 12 de finanças pessoais e MEI, 6 de produtividade, 4 de fora do Brasil |
| Estilo | Verde-água e roxo, fonte sem serifa, sem filtro, legenda curta, tom próximo e direto, termina com pergunta |
| Números de hoje | 2.000 visitas/mês, 180 cadastros, 60 usaram, 12 pagam (R$ 19/mês) |
| Empresas | Contadores que atendem MEI. Canal: LinkedIn e e-mail |

**Pendências:** TikTok e YouTube são contas novas, entram em aquecimento (regra 11).

## 2. Ficha dos canais "Agora"

### Instagram da marca
| Campo | Ficha |
|---|---|
| Para quem | MEI que fatura até R$ 81 mil por ano e mistura conta pessoal com a do negócio |
| Objetivo | Visitas no `lumi.app/ig` e cadastros |
| Passo a passo | 1. Segunda: pauta com 10 peças. 2. Cada peça com 4 ganchos. 3. Versões de teste uma por hora. 4. Vencedora no perfil no dia seguinte. 5. Mesma peça no LinkedIn das fundadoras. |
| O que falar | MEI iniciante: "Saiba quanto sobrou no mês sem abrir planilha." MEI que já fatura bem: "Separe o seu dinheiro do dinheiro da empresa em 1 minuto." |
| Cadência | 2 por dia na semana 1. Sobe para 3 se a média não cair |
| Número que mostra se está dando certo | Posts acima de 2x o normal: meta de 2 na semana 1 |
| Automático | Agendamento pelo próprio Instagram. Publicar, aprovar e responder é com uma pessoa |

### LinkedIn das fundadoras
| Campo | Ficha |
|---|---|
| Para quem | Contadores, outros MEIs e quem acompanha a construção do app |
| Objetivo | Seguidores novos e conversas com contadores |
| Passo a passo | 1. A skill escreve 3 rascunhos por fundadora. 2. Ela ajusta e aprova. 3. Publica às 8h ou às 12h. 4. Responde todos os comentários no mesmo dia. |
| O que falar | Contador: "Seus clientes MEI chegam com as contas organizadas." Outro fundador: "O que aprendi construindo um app para MEI." |
| Cadência | 3 posts por semana por fundadora |
| Número | Visitas no `lumi.app/in` e pedidos de conversa |
| Automático | Nada. É a voz delas |

### Mensagens para contadores
| Campo | Ficha |
|---|---|
| Para quem | Escritórios de contabilidade com carteira de MEI |
| Objetivo | Conversa de 15 minutos para indicar o app aos clientes |
| Passo a passo | 1. Lista de 150 contatos na segunda. 2. Mensagem com o vídeo vencedor. 3. Lembrete só uma vez, 3 dias depois. 4. Planilha: enviada, respondeu, conversou, fechou. |
| O que falar | "Oi, [nome], tudo bem? Vi que vocês atendem MEI. Gravei um vídeo de 20 segundos mostrando como o cliente chega com o mês fechado: [link]. Faz sentido para o escritório?" |
| Cadência | 150 por semana, 30 por dia útil |
| Número | Respostas a cada 100. Venda: régua de 1% |
| Automático | Lista e rascunho. O envio é feito por uma pessoa, dentro do limite da plataforma |

### Ativação de quem já se cadastrou
| Campo | Ficha |
|---|---|
| Para quem | As 120 pessoas que se cadastraram e não usaram |
| Objetivo | Primeiro uso em até 2 dias |
| Passo a passo | Dia 0: "Cadastre a primeira venda e veja seu lucro." Dia 1: lembrete com vídeo de 15 s. Dia 2: convite para 10 minutos com uma fundadora |
| Número | % que usou em até 2 dias. Hoje: 33% (60 de 180) |
| Automático | E-mail e WhatsApp do dia 0 e 1. A conversa do dia 2 é com uma pessoa |

**Regra de custo:** LTV estimado = R$ 19 × 10 meses = R$ 190. Cada cliente pago pode custar até R$ 38. Anúncio só quando um post passar do normal várias vezes.

## 3. Pesquisador: o que passou do normal (segunda)
Rodado com `python3 -I scripts/acima_do_normal.py examples/posts-exemplo.csv`:

| Vezes o normal | Perfil | Formato | Gancho | O que adaptar |
|---|---|---|---|---|
| 4,2x | @referencia.financas | Carrossel | "Você sabe quanto sobrou no mês?" | Pergunta direta + 5 slides com a conta passo a passo |
| 4,1x | @referencia.produtividade | Reels | "Fechei o mês em 10 segundos" | Resultado rápido mostrado na mão, com cronômetro na tela |
| 4,3x | @lumi.financas | Carrossel | "Fechei o mês em 10 segundos" | Nosso vencedor: repetir com 10 versões |

## 4. Pauta da semana 1 (Instagram, 2 por dia)
Cada peça tem 4 ganchos. As versões vão primeiro para teste. A vencedora vai ao perfil no dia seguinte e, na mesma hora, para o LinkedIn.

| Dia | Hora | Peça | Formato | Ganchos |
|---|---|---|---|---|
| Ter | 9h | Quanto sobrou no mês | Reels 20 s, celular na mão | 1. "Você sabe quanto sobrou no mês passado?" 2. "Fiz a conta em 10 segundos." 3. "Seu lucro não é o que entra na conta." 4. "MEI: pare de chutar o lucro." |
| Ter | 15h | 3 erros de MEI com dinheiro | Carrossel 6 slides | 1. "3 erros que somem com o lucro do MEI." 2. "Eu fazia o erro 2 todo mês." 3. "O erro 3 ninguém conta." 4. "Antes de pagar o DAS, olhe isso." |
| Qua | 9h | Fechei o mês em 10 segundos (versão 2 do vencedor) | Reels 15 s, cronômetro | 1. "Cronometrei: 10 segundos para fechar o mês." 2. "Contador odiou isso (brincadeira, amou)." 3. "Mês fechado antes do café esfriar." 4. "Sem planilha, sem fórmula." |
| Qua | 15h | Conta pessoal x conta do negócio | Carrossel antes e depois | 1. "Seu dinheiro e o da empresa estão misturados?" 2. "Separei em 1 minuto." 3. "O jeito mais simples de não misturar." 4. "Isso mudou meu fim de mês." |
| Qui | 9h | Bastidor: o que mudamos depois de uma reclamação | Reels com a fundadora | 1. "Um cliente reclamou e a gente mudou o app em 2 dias." 2. "A crítica mais útil que recebemos." 3. "Erramos nisso." 4. "O que um MEI me ensinou essa semana." |
| Qui | 15h | Quanto guardar para o DAS | Carrossel com conta | 1. "Quanto separar por mês para o DAS?" 2. "A conta que evita susto no dia 20." 3. "Faça essa conta uma vez só." 4. "MEI que não separa, sofre no dia 20." |
| Sex | 9h | Fechei o mês em 10 segundos (versão 3) | Reels, outra pessoa | 1. "Minha mãe fechou o mês do salão em 10 segundos." 2. "Até quem odeia número fecha o mês assim." 3. "Teste: 10 segundos." 4. "Ela não acreditou no resultado." |
| Sex | 15h | Pergunta da semana | Carrossel de 1 slide | 1. "Qual a parte mais chata de fechar o mês?" 2. "Conta aqui: você sabe seu lucro?" 3. "Planilha ou caderninho?" 4. "O que você faria com 1 hora a mais por mês?" |
| Seg | 9h | Repost do vencedor da semana com gancho novo | Igual ao vencedor | Escolhido no relatório |
| Seg | 15h | Adaptação de referência de fora do Brasil | Carrossel lista | Escolhido pelo Pesquisador |

**Legenda modelo (estilo da marca):**
> Fechei o mês em 10 segundos e descobri que o lucro era metade do que eu achava. Agora eu separo o meu dinheiro do da empresa todo dia 1. E você, sabe quanto sobrou no mês passado?

**Fundadoras (LinkedIn, 3 cada):** o número da semana (cadastros e primeiro uso), o que deu errado e foi consertado, e uma conversa com um MEI (com autorização).

**TikTok e YouTube:** dias 1 a 5 de aquecimento, de 20 a 30 minutos por dia, feito por uma pessoa. Primeiro post no dia 6, com a peça vencedora do Instagram.

## 5. Relatório da segunda seguinte (modelo preenchido com exemplo)
```
1. Visualizações: média 1.050 por post (semana anterior: 870) · 10 posts
2. Passaram de 2x o normal: 2
   - "Fechei o mês em 10 segundos" v2 · Instagram · 4,1x
   - "3 erros de MEI" · Instagram · 2,3x
3. Visitas: IG 410 · LinkedIn 95 · Mensagens 40
4. Cadastros 64 · usaram em até 2 dias 29 (45%)
5. Mensagens: 150 enviadas · 6 responderam a cada 100 · 3 conversas · 0 vendas
6. Repetir: gancho de resultado rápido (10 versões)
   Parar: carrossel de 1 slide (abaixo do normal 2 semanas)
   Próxima semana: subir para 3 posts por dia, já que a média não caiu
```
