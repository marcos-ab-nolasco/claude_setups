# Autorização

Ache a **chave de tenant** (organização, conta, ou o próprio usuário) antes de julgar qualquer consulta. Todo id vindo do cliente é suspeito.

Para cada operação do alvo, em **toda** superfície que chega nela (rota, server action, webhook, job, ferramenta de IA/MCP, admin):

| Operação e superfície | Quem age / dono do dado | De onde vem o escopo | Checagem de permissão e de cada id | Efeito | Teste que prova |
|---|---|---|---|---|---|

Separe as cinco perguntas; passar em uma não prova as outras: está logado? pertence a este tenant? pode fazer esta operação? o plano pago inclui? pode ver **este** registro?

Confira:
- **Lista e item:** a lista filtra, e o acesso direto por id também?
- **Ids dentro do corpo:** chave estrangeira anexada e tenant de destino são validados?
- **Lote:** o que acontece com o lote quando um id é proibido?
- **Botão escondido não é permissão:** a ação no servidor checa?
- **Trabalho adiado:** quem perdeu o acesso entre enfileirar e executar ainda age?
- **Consulta sem escopo:** não é vazamento se a autorização acontece antes de qualquer resposta ou efeito. Confirme.
- **Ferramenta de IA:** a execução direta checa, ou só a listagem e a tela de confirmação?

Prova: no mesmo teste de operação, um caso permitido e um **negado com dois usuários**, conferindo que não saiu dado nem efeito. Separe violação confirmada, prova ausente, política indefinida e exceção justificada.
