---
name: trafego-pago
description: >
  Opera tráfego pago no Meta com duas estruturas: teste e controle, e teto de
  lance por ângulo. Explica como cada uma funciona e em que caso usar uma ou
  outra. Use quando for ligar, cortar ou escalar anúncio, escolher a estrutura,
  ou quando pedirem /trafego-pago.
---

# Tráfego pago

Estrutura não faz milagre. Ela só organiza o teste. Oferta fraca, criativo que não prende e página que não vende continuam sem vender. De 100 anúncios, 1 ou 2 acertam. Se nenhum gasta, o problema é a oferta, não a montagem da campanha.

Duas estruturas. A conta roda uma. Não mistura as duas na mesma conta.

Uma oferta por conta de anúncio. Uma página por oferta. Não duplica o mesmo anúncio na mesma conta: ele briga consigo no leilão.

Orçamento mudado no mesmo dia não conta como prova. O dia seguinte, inteiro, no valor novo, é que mostra.

## Qual usar

Usa teste e controle quando a conta ainda não tem um CPA. Sem esse custo, um teto de lance é chute. Usa também quando a venda não cai no último clique: um criativo prepara, outro fecha dias depois, e cortar o anúncio isolado mata a entrada. O que passa vai pra uma controle só. O teto de lance, nesta estrutura, espera esse CPA existir.

Usa teto de lance quando já se sabe quanto se pode pagar por compra, e o leilão tem que parar acima disso desde o primeiro dia. Os 3 primeiros dias respondem se gasta e se o funil converte. A pré-escala mexe só no orçamento. A escala grande sai do teto e vai pra outra conta.

Nenhuma das duas salva oferta que ninguém quer. As duas leem a mesma coisa no começo: gastou ou não gastou.

## 1. Teste e controle

A de cima é a campanha. A de baixo é a leitura. Sem a leitura, a estrutura erra.

```
cada teste = uma campanha nova
        |
        v
controle = uma campanha só, com o que passou
        |
        v
teto de lance = só na controle, depois que o CPA da conta existe
```

As duas campanhas são CBO, com um conjunto. O conjunto leva os anúncios. O público não se fatia copiando o mesmo anúncio. A fatia é o criativo.

No teste, no mínimo 3 criativos. Cada um difere dos outros em formato e em texto. Sobe sabendo o ângulo, o formato e quem aquilo alcança. Menos peça, com motivo.

Orçamento do teste: 1 CPA por criativo, e nenhum criativo entra com menos de R$ 30. Não espalha R$ 30 em dez peças.

A controle recebe só o que passou. Orçamento dela: 1 CPA por peça.

O número que decide é o CPA da conta inteira, o gasto dividido pelas vendas de verdade. Não decide por último clique. Não decide pelo ROAS que a plataforma mostra no anúncio.

### Leitura

Antes de cortar, olha duas coisas e só essas:

1. Gastou ou não gastou.
2. O CPA da conta inteira subiu ou caiu.

O início de checkout no primeiro dia é leitura. Não é a régua do corte.

A jornada conta. Um criativo de conteúdo prepara. Um de prova fecha dias depois. Quem olha só a marcação do último clique pausa o que preparou, e a peça que vendia cai junto. O teste que gastou e não marcou venda pode ter achado gente nova. A plataforma mostra pra essa gente o anúncio que já vende. Pausar esse teste corta a entrada.

O dado fica no domínio da oferta. Não usa rastreador automático que recebe o webhook da venda. Quem recebe o webhook vê a oferta inteira. A visita da página e o início do checkout precisam aparecer com o mesmo identificador. A venda do dia 1 ou 2 casa pelo código que foi no link do checkout.

### Corte do teste

Primeira vez do produto: tem que vender no primeiro ou no segundo dia.

Já existe campanha vendendo: o teste fica 3 dias antes da decisão.

- Não gastou: corta. Não isola a peça esperando.
- Gastou e o CPA da conta caiu: passa pra controle.
- Gastou e o CPA da conta subiu: corta.
- Criativo que não gasta não fica no ar por estar bonito.

O que passou fica na controle e pode continuar no teste enquanto o CPA do teste estiver até 2 vezes o preço do produto. Passou disso: mata o teste e deixa a peça só na controle.

### Corte da controle

Mata a peça que ficar uma semana sem gastar.

Mata a peça cujo CPA passar de 2 vezes o preço do produto.

### Escala

Sobe 20% do orçamento a cada 2 dias. Não triplica no dia da venda.

Mais criativo que passou é mais escala. Nem todo nicho escala. O primeiro alvo é lucro de 1 a 2 mil por dia. 5 mil por dia é outro jogo.

Criativo novo não entra dentro da controle. Vira campanha de teste nova. O que passar entra no único conjunto da controle.

O teto de lance entra por último, só na controle, e só depois que a conta já tem um CPA. O teto nasce desse CPA. Não começa teste dentro de campanha com teto. Se a controle parou de gastar depois do teto, espera o dia seguinte antes de mexer.

## 2. Teto de lance

O teto de lance é o máximo que se paga por compra. O teste já nasce com esse teto e com orçamento baixo. A pré-escala tira o limite de gasto e deixa o criativo decidir quanto gasta. O lance não se mexe nessa fase.

Duas montagens, e a conta usa uma:

- Uma campanha, com um conjunto por ângulo.
- Uma campanha por conjunto.

Nos 3 primeiros dias o que importa é volume e se o funil converte. Não gastar já é resposta.

Na pré-escala só sobe o orçamento, de 20% a 50%. Quando instabiliza, reduz até o teto. No exemplo, o gasto fica abaixo de 7 mil por dia. O lugar preferido é abaixo do teto, não esticado acima dele.

Escala grande, no exemplo acima de 15 mil por dia, não é esticar o teto. É outra conta, sem teto de lance, com os anúncios que gastaram pouco e venderam.
