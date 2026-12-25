# Repetição e provedor

**O teste:** a primeira tentativa deu certo, a resposta se perdeu, o mesmo comando chega de novo. Compare linhas, totais, resposta e efeitos depois de cada tentativa.

## Identidade do comando
Para cada escrita que cria, soma ou envia, diga: o que conta como **um** comando, quem pode repetir, qual id o identifica, por quanto tempo e onde isso é imposto. Diga também a ação parecida que **precisa** funcionar (dois débitos iguais de propósito).

- UUID gerado no servidor a cada tentativa não identifica o comando. O id nasce na intenção e sobrevive a reconexão, retry e reinício do worker.
- Botão desabilitado, transação sozinha ou consulta antes do insert não protegem. Índice único com upsert protege; confira colunas, nulos e exclusão lógica no índice real.
- Chave amarrada a dono, tenant e operação. Mesma chave com conteúdo diferente é conflito, sem vazar o resultado do outro.
- Job: enfileirar uma vez é diferente de executar o corpo uma vez. Webhook: id da entrega é diferente do evento de negócio.
- "Definir o valor X" pode repetir sem mudar a linha e ainda assim mandar o segundo e-mail.

## Chamada externa
| Pergunta | Conserto |
|---|---|
| O timeout é explícito e menor que o de quem chama? | definir no adaptador |
| Quem repete: cliente HTTP, job ou usuário? As camadas multiplicam? | um dono do retry por chamada |
| Repetir cobra ou envia de novo? | chave de idempotência do provedor, ou buscar pela nossa referência antes de criar |
| 429 e `Retry-After` são respeitados? | adiar o job; uma chamada externa por job |
| Toda falha chega ao domínio como um tipo conhecido? | traduzir no adaptador, com um caso geral |
| Webhook: assinatura conferida, evento sem duplicar, evento velho não apaga o novo? | guardar o id; comparar o horário do provedor |
| O que o usuário vê com o provedor fora? | dado guardado com a idade dele e opção de tentar de novo |

Trace por chamada: timeout, 5xx, 429, corpo quebrado e sucesso com resposta perdida.
