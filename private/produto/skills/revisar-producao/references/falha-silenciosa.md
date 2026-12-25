# Falha silenciosa

**A pergunta:** se isto quebrar hoje à noite, quem fica sabendo, por qual sinal, e o que faz?

| Lente | Pergunta | Conserto |
|---|---|---|
| Engolida | um `catch` amplo ou valor padrão transforma falha em sucesso, lista vazia ou zero? | deixar falhar, ou devolver um tipo de erro e registrar uma vez na borda |
| Sinal | a falha gera log no nível certo, evento de erro ou métrica? | um sinal, no dono do resultado; resultado esperado é `info` |
| Contexto | o log tem os ids para achar a linha? | metadado estruturado, sem dado pessoal nem payload |
| Job mudo | esgota as tentativas sem ninguém ver? | gancho de falha final |
| Estado preso | uma linha pode ficar `pending` para sempre? | varredura, timeout ou métrica de idade |
| Reparo | dá para repetir ou corrigir sem deploy? | ação de admin ou comando documentado |
| Alerta | o que separa fluxo quebrado de fluxo parado? | alerta na taxa de falha **ou na ausência de sucesso** |

Um sinal por falha, em quem conhece o resultado; log em todo ramo é ruído. Monitor e painel são proposta: você leu o código, não a configuração ao vivo.
