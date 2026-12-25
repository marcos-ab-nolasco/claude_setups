# Corrida e commit

## Corrida
**Só é achado com dois atores e a ordem que quebra.** Atores: duas abas, clique duplo, web e app, webhook e job de sincronização, dois retries, dois nós do mesmo cron. Escreva os passos de A e B e a ordem ruim.

| Corrida | Sinal | Conserto |
|---|---|---|
| Checar e agir | contagem, limite ou "existe?" seguido de insert | um comando atômico: índice único com upsert, ou update com a condição no `WHERE` |
| Atualização perdida | dois leem a linha e gravam todos os campos | gravar só o que mudou, ou travar a linha na transação que decide |
| Registro velho | escrita feita com algo carregado antes | recarregar dentro de quem grava |
| Trabalho duplicado | dois jobs na mesma entidade | chave única, ou reserva por update condicional |
| Ordem de lock | duas transações travam as mesmas linhas em ordem diferente | uma ordem fixa, em geral por id |

Restrição do banco vence lock, e lock vence processo único. Teste com transações que compartilham a conexão não prova corrida: teste os dois ramos do comando atômico (quem ganha e quem perde).

## Efeito e commit
Efeito é o que o rollback não desfaz ou outro processo vê: e-mail, push, evento, cache, chamada a provedor, job em fila separada. Para cada um: qual transação é dona da escrita, onde o efeito roda, quem observa. Suba pelos chamadores até o commit mais externo.

| Achado | Conserto |
|---|---|
| Efeito antes do commit: quem recebe lê a linha antiga | devolver os fatos e rodar o efeito depois do commit |
| Efeito sobrevive ao rollback | mover para depois, ou job gravado na mesma transação |
| Efeito perdido: o processo morre entre commit e efeito | outbox na mesma transação, com entrega idempotente |
| Chamada externa dentro da transação | chamar fora, com chave de idempotência, e gravar |
| Cache limpo antes do commit | limpar depois: um leitor no meio recoloca o valor velho |
