# Checkout no Brasil

Para Hotmart, Kiwify, Mercado Pago, Stripe, Asaas e parecidos. Campos, nomes de evento e telas mudam: **abra a documentação atual do checkout** antes de escrever código, e diga qual página leu.

## Quem envia a compra?
Decida um dono e escreva: o checkout (integração nativa com o pixel), o seu servidor (webhook) ou os dois. Pergunte primeiro o que **já** está ligado: integração nativa mais código próprio é a causa comum de venda em dobro.

Com dois emissores, `event_name` e `event_id` são **idênticos**, letra por letra. Use o id do pedido que o checkout devolve nos dois lados. Se a integração nativa não expõe o id dela, escolha um emissor só.

## Pix e boleto
Pedido criado não é venda. `Purchase` sai quando o pagamento é **confirmado**, pelo webhook, porque a pessoa costuma pagar no aplicativo do banco e não voltar à página de obrigado. Conte Pix gerado em evento separado: a diferença entre gerado e pago é dinheiro a recuperar.

O webhook chega horas depois e sem o navegador. Guarde na criação do pedido o que identifica a visita: UTMs, `fbclid`/`gclid`, cookies `_fbp` e `_fbc` e o consentimento. Sem o dado, mande sem o campo: **identificador inventado estraga a atribuição**. Hora do evento é a do pagamento.

Webhook: confira a assinatura, ignore repetido pelo id e trate reembolso e contestação.

## Valor
`value` é o cobrado, `currency` é `BRL`. Decida e escreva se order bump entra no mesmo evento. Juros de parcelamento não são receita sua. O total que vale é o do checkout; painel de anúncio serve para comparar anúncios.

## LGPD
Mande só o necessário e com hash o que a plataforma pede com hash. A política de privacidade nomeia quem recebe. Ferramenta de marketing só dispara depois do consentimento onde ele for a base usada. Assunto sensível (saúde, finanças) não vai no nome do evento nem na URL.

## Prova
Compra de teste com cada meio de pagamento que o checkout permite testar. Compra real, mesmo pequena, só com o ok do usuário. Para cada uma: 1 pedido, 1 evento no destino, valor e moeda certos, UTM presente. O que não deu para testar sai escrito como **não verificado**.
