# Deploy e migração

Descubra a estratégia (Dockerfile, compose, CI, plataforma). Com troca gradual, por alguns minutos o código velho e o novo dividem banco, fila e cache. Mesmo parando tudo, jobs, dados e tokens atravessam a versão. App instalado fica velho por meses.

| O que atravessa | Quebra quando | Ordem segura |
|---|---|---|
| Coluna | o velho insere sem a nova ou lê a removida | criar anulável ou com padrão → deploy → preencher → exigir; remover em versão posterior |
| Enum ou status | o velho não conhece o valor | quem lê sobe antes de quem grava |
| Argumentos de job | uma versão enfileira, a outra executa | chave nova opcional; aceitar o formato velho até a fila esvaziar |
| Nome de job ou fila | o job na fila aponta para nome que sumiu | manter o velho delegando por uma versão |
| Valor em cache | uma versão grava, a outra lê | versão na chave, ou aceitar os dois |
| Sessão, token | emitido antes, conferido depois | aceitar os dois até vencer |
| API pública | cliente antigo manda o pedido antigo | só acrescentar |

**Pergunta do rollback:** depois que esta versão gravar dados, a anterior ainda consegue ler? Se não, diga que a mudança é só de ida e divida.

## A migração em si
Descubra banco, versão, runner e se ele abre transação. Leia o SQL gerado. Para cada comando: que lock pega, o que ele bloqueia, por quanto tempo, e se varre ou reescreve a tabela. Sem saber o tamanho da tabela, escreva "escala desconhecida" e pergunte.

No Postgres, confira na documentação da versão em uso: índice em tabela viva com `CONCURRENTLY` (fora de transação), chave estrangeira e `CHECK` com `NOT VALID` e depois `VALIDATE`, e `lock_timeout` definido.

Carga de dados: lote por chave estável, progresso salvo, e o que acontece ao parar no meio e rodar de novo com gente gravando.
