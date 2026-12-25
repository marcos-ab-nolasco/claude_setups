# Meta Ads

Especialista em anúncios no Facebook e no Instagram, em português e para o mercado brasileiro. Nove modos num só lugar: contexto da marca e ICP, ângulos e ganchos, diagnóstico de campanhas, custo real por lead qualificado, anúncio x página de destino, escolha de canais com plano de 90 dias, montagem de campanha, checagem de política e briefing de criativos.

Não acessa a sua conta de anúncios e não gasta créditos: trabalha com o que você exporta do Gerenciador e do CRM, ou cola na conversa.

## Checklist: o que você precisa antes de começar
- [ ] Informações do negócio: produto, preço, margem e quem é o cliente ideal (a skill faz a entrevista)
- [ ] Para diagnosticar: exportação CSV do Gerenciador de Anúncios, últimos 7 a 30 dias
- [ ] Para o custo real por lead: exportação do CRM com a UTM de cada lead, se foi qualificado e o valor da venda
- [ ] Para ângulos: avaliações, comentários e mensagens de clientes, ou links públicos (Biblioteca de Anúncios, Reclame Aqui)
- [ ] Python 3 instalado para os scripts, ou uma planilha (as regras estão nas referências)

## Como usar
Peça em linguagem normal, por exemplo:
- "Monte o contexto da minha marca para anúncios"
- "Ache os ângulos que convertem nessas avaliações"
- "Diagnostique minhas campanhas: o que cortar, manter ou escalar" (anexe o CSV)
- "Qual o custo real por lead qualificado?" (anexe o CSV do Gerenciador e o do CRM)
- "Esse anúncio passa na política do Meta?"

Os scripts também rodam sozinhos:
```bash
python3 -I scripts/diagnosticar_campanhas.py examples/export_exemplo.csv diagnostico.csv --roas-alvo 3
```
```bash
python3 -I scripts/cac_por_lead.py examples/export_exemplo.csv examples/leads_crm_exemplo.csv cac.csv
```

## Guia visual
Abra `guia/central-de-midia.html` no navegador (dois cliques no arquivo). São três telas, com dados fictícios:
1. **Resultado final:** indicadores, funil e a decisão por campanha (cortar, ajustar, manter, escalar), com os insights da semana.
2. **Ler os insights:** calculadora do CPA máximo a partir do preço e da margem, teste de uma campanha com as mesmas regras do script e o roteiro de leitura de toda segunda.
3. **Caminho de integração:** as 7 etapas para ligar o gasto dos anúncios às vendas do seu produto, cada uma com o critério de "pronto quando".

## Instalação no Claude Code
Copie a pasta `meta-ads` para `~/.claude/skills/` (para todos os projetos) ou para `.claude/skills/` dentro do projeto.

## Licença
Criado por **Jaqueline Amaro**.
Pode usar de graça no seu negócio, nos seus projetos (inclusive comerciais) e com seus clientes, com crédito à autora.
Só não pode vender a skill, cobrar acesso a ela ou colocá-la dentro de curso ou produto pago sem autorização. Detalhes em [LICENSE.md](LICENSE.md).
