# Data e dinheiro

## Data
Ache o dono do relógio no projeto e qual fuso vale: um por aplicação, por tenant ou por usuário.

| Achado | Conserto |
|---|---|
| Data UTC decide um dia que o usuário vê (no Brasil, à noite o UTC já é amanhã) | "hoje" local, do dono do relógio |
| Serviço, consulta ou job lê o relógio por dentro | receber a data (`hoje`, `em`) de quem chama |
| `CURRENT_DATE` ou `now()` decidindo período no SQL | data como parâmetro |
| `+30`, `+365`, dia 31 | somar meses e ajustar ao tamanho do mês |
| Fim do período incluído ou excluído sem querer; data comparada com horário | mesmo tipo e limite explícito |
| Duas telas cortam o mesmo período de formas diferentes | um dono da janela |

O instante de um evento fica em UTC; só dia, janela e texto para o usuário usam o fuso local. Teste com data explícita: 23:30 e 00:30 locais na virada do mês, dia 31 em fevereiro, 31 de dezembro.

## Dinheiro
Trace cada valor da origem à tela: quantia, moeda, escala, sinal, onde arredonda e o que aparece.

- Inteiro em centavos ou decimal exato, nunca float binário. A moeda anda com a quantia.
- Arredonda uma vez, no ponto que a política define; a soma das parcelas fecha com o total.
- Valor ausente não é zero.
- Bruto, líquido, taxa e desconto têm nomes diferentes.
- Teste com o esperado escrito à mão, o menor valor possível e a conta de volta (estorno total zera).

Mudar arredondamento ou política financeira é decisão do usuário, não conserto.
