---
name: mkt-7-trafego
description: "Planeja e lê anúncio na Meta para oferta de baixo preço: CPA máximo, estrutura de teste, quando cortar, esperar ou escalar."
argument-hint: "[planejar, ou o CSV do Gerenciador]"
disable-model-invocation: true
---

# Tráfego na Meta

Estrutura organiza o teste; quem vende é oferta, criativo e página. Você **não liga, não pausa e não muda verba**: entrega a decisão e o usuário executa.

Leia `docs/marketing/oferta.md`, `aprendizados.md` e o rastreio. Sem compra de teste chegando ao destino, pare e sugira `/mkt-6-rastreio`: sem isso, todo número abaixo é ficção.

Os limites desta skill são **regra prática**, não norma da Meta. Quando a decisão depender de como a plataforma funciona, confira na documentação atual e cite.

## 1. O número que manda
`CPA máximo = margem por venda × parte que aceita investir` (a conta está em `oferta.md`). No Brasil, desconte o tributo repassado pela Meta sobre o valor pago (12,15% segundo a imprensa em 2026; confirme na fatura): só o resto vira anúncio. Calcule o CPA com o valor **pago**, não com o gasto que o painel mostra, se eles diferirem.

`CPA real = tudo que pagou ÷ vendas confirmadas no checkout`. O painel serve para comparar anúncios entre si; não some vendas de Meta e Google.

## 2. Montar o teste
- Uma campanha de teste, um conjunto, público aberto no país, **3 a 5 criativos de conceitos diferentes**. Trocar uma palavra ou uma cor não é conceito novo.
- Orçamento por dia: cerca de 1 CPA máximo por criativo. Não cabe? Menos criativos.
- Diga antes o total que aceita perder: `3 × CPA máximo × nº de criativos` é o preço de descobrir.
- Otimize por compra. A referência conhecida é de uns 50 eventos por conjunto por semana para estabilizar: se a verba não chega lá, conte com oscilação e julgue por mais dias.
- Antes de ligar: abra o anúncio pela prévia **no navegador do Instagram, no celular**, e vá até o checkout.
- **Lance:** comece no volume mais alto. Teto de lance só com CPA próprio já medido. O lance não é o custo que aparece no relatório, e lance igual ao preço não garante empate.

## 3. Ler
Espere o dia inteiro seguinte a qualquer mudança. Decida nesta ordem e pare na primeira que servir:

| # | Situação do criativo | Decisão |
|---|---|---|
| 1 | gastou pelo menos 3× o CPA máximo com 0 venda, 5× com 1, ou 6× com 2 | **CORTAR** |
| 2 | menos de 3 vendas, abaixo desses gastos | **ESPERAR** |
| 3 | 5 ou mais vendas e CPA até 0,8× o máximo | **ESCALAR** |
| 4 | CPA até 1,0× | **MANTER** |
| 5 | CPA até 2,0× | **CONSERTAR** uma peça |
| 6 | CPA acima de 2,0× | **CORTAR** |

"Gastou" é o valor **pago**, com tributo; "venda" é pagamento confirmado no checkout. A linha 1 vem de conta: um anúncio que está no CPA máximo tem uns 37% de chance de zero venda ao gastar 1×, e só uns 5% de cair em cada um desses três casos.

Antes da tabela, some a perda do teste: `pago − vendas × margem`. Bateu o total que aceitou perder (seção 2)? Pare o teste inteiro, seja qual for a linha. O total não foi combinado? Pergunte.

O criativo que apresenta e o que fecha a venda podem ser diferentes: antes de cortar um que gastou bem, veja se o **CPA da conta** piorou ou melhorou com ele no ar. Criativo que nem gastou não foi reprovado, só não foi testado.

## 4. Consertar a peça certa
| Fraco | Mexa em |
|---|---|
| poucos passam de 3 s | o que se vê no gancho |
| caem entre 3 e 15 s | a ponte |
| assistem e não clicam | promessa ou pedido |
| clicam e não compram | página: promessa igual à do anúncio na primeira tela, mesmo preço, uma ação só, abre rápido no celular, garantia e dúvidas respondidas |
| chegam ao checkout e param | meio de pagamento, valor surpresa, Pix gerado e não pago |

Uma peça por vez.

## 5. Escalar
Suba cerca de 20% e olhe por 2 dias inteiros antes de subir de novo; piorou além de 1,5×, volte ao valor anterior. Criativo novo nasce na campanha de **teste** e só vai para a que vende depois de aprovado. Crescimento vem mais de conceito novo que de verba. Frequência subindo com CPA piorando pede criativo, não lance.

## 6. Política
Sem afirmar característica da pessoa ("você, que está endividado"), sem promessa de resultado, sem antes e depois enganoso, sem rosto de terceiro. IA realista é rotulada. Tema sensível: leia os padrões de publicidade da Meta antes.

## Entregar
Tabela `criativo | gasto | vendas | CPA | × do máximo | decisão | motivo`, o CPA da conta, **uma** ação para agora, a data da próxima leitura e o que não dá para concluir. Registre em `docs/marketing/aprendizados.md` o que ficou provado.
