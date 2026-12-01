# Fase 4 — Business Model Canvas

Versão visual: [canvas.html](canvas.html) e [canvas.pdf](canvas.pdf).

> Projeto acadêmico FIAP, sem relação com a empresa Agrosmart. **Nada abaixo está validado**; são hipóteses a testar com o roteiro de [validacao.md](validacao.md). "AgroSmart" é o nome acadêmico: um negócio real precisaria de outro nome, após consulta ao INPI.

**Posicionamento:** triagem de doença em planta por foto, revisada por agrônomo, para o pequeno produtor de tomate e batata.

| Bloco | Conteúdo |
|---|---|
| Segmentos de clientes | Paga: agrônomo autônomo ou pequena assistência técnica. Usa: pequeno produtor de tomate e batata atendido por ele |
| Proposta de valor | Triagem em segundos; na dúvida, um agrônomo confirma. O sistema diz quando não sabe. Não indica produto nem dose |
| Canais | Link web enviado pelo agrônomo; dias de campo e extensão rural; alerta por e-mail |
| Relacionamento | O agrônomo é o rosto do serviço; fila com prazo; apoio no início da safra |
| Fontes de receita | Pacote de laudos revisados; cota gratuita de triagem automática. Preço a definir |
| Recursos-chave | Modelo e software; fotos de campo revisadas (a construir); agrônomos revisores |
| Atividades-chave | Revisar, coletar e rotular, medir erro, retreinar |
| Parcerias-chave | Assistência técnica; curso de agronomia ou extensão; provedor de nuvem e IA |
| Estrutura de custos | Hospedagem, chamadas ao generalista, hora do revisor, desenvolvimento, suporte e aquisição |

## O que o protótipo já sustenta

| Promessa | Situação |
|---|---|
| Triagem por foto | Funciona (12 condições; fora delas, só com o Gemini) |
| Dizer quando não sabe | Funciona (limiar de 60%) |
| Revisão por agrônomo | Funciona em versão simples (`/revisao`), sem prazo, cobrança ou notificação ao produtor |
| Precisão no campo | **Não medida** |
| Cobrança e cota | **Não implementadas** |

## Escala (hipótese)

O software escala com mais contêineres e uma fila maior; a revisão humana não. O ponto a testar é quantos laudos um agrônomo revisa por hora e que parcela chega à fila. Cada correção vira exemplo rotulado, o que pode reduzir essa parcela com o tempo, depois de retreino.
