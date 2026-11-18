# Exemplo canônico: reembolso de viagem com subtetos

Caso inventado. A regra chegou pronta num ticket e foi implementada fiel. A revisão a derrubou com um contraexemplo.

## 1. Regra fixada

Ticket: `disponível hospedagem = (700 − hospedagem gasta) − excesso táxi − excesso refeição`. O excesso é o gasto acima da faixa da categoria. Cada campo foi conferido no schema do relatório de despesas.

## 2. Invariante

A política de viagem: hospedagem ≤ 700 **e** total da viagem ≤ 1.000. Táxi e refeição têm faixas de 150 cada. Em campos do relatório:

```
disponível hospedagem = min(700 − hospedagem gasta,
                            1.000 − total gasto)
```

## 3. Condições de igualdade

Com `excessos` = soma dos gastos acima das faixas e `folgas` = soma do que falta para encher as faixas, a álgebra dá:

```
invariante − regra = min(excessos, folgas)
```

A regra iguala o invariante só em dois casos: nenhuma faixa estourou, ou nenhuma faixa tem folga. Uma faixa estourada junto com outra com folga faz a regra descontar a mais.

## 4. Contraexemplo

Caso base, o do ticket: hospedagem gasta 0; táxi 250 (excesso 100); refeição 150 (cheia). Um campo mudado: refeição 0.

| | regra | invariante |
|---|---|---|
| caso base (refeição cheia) | 600 | 600 |
| refeição 0 | 600 | 700 |

Quem perde: o viajante. A regra bloqueia 100 de hospedagem que cabiam na política. O erro é conservador e limitado à folga de uma faixa (até 150 por viagem).

## 5. Fonte auditada

O relatório imprime `TETO DA VIAGEM` e `TOTAL GASTO` no cabeçalho, acima das colunas por categoria. O termo do invariante já existia pronto. A regra o reconstruía a partir das colunas de excesso.

## 6. Teste que discrimina

`test_refeicao_zerada_nao_desconta_o_excesso_do_taxi`: caso base com refeição 0, espera 700. Nenhum dos testes originais distinguia as duas fórmulas, porque todos variavam o excesso do táxi com a refeição cheia.

Veredito: a regra é mais conservadora que o invariante. A fórmula fiel é o `min` do passo 2.
