# Fase 4 — Roteiros dos vídeos

A Fase 4 tem dois vídeos com papéis diferentes:

| Vídeo | Entregável | Obrigatório? | Duração |
|---|---|---|---|
| **1. Modelo de negócio** | Item 3 — explicar o modelo de negócio e a proposta de valor | **Sim** | 2 a 4 min |
| **2. Fluxo em funcionamento** | Item 1 — "prints ou vídeo curto" do pipeline | Não (os prints bastam) | 30 a 90 s |

Regras para os dois:

- Digam sempre o que é **simulado** (sensores, irrigação, e-mail) e o que é **hipótese** (preço, mercado, disposição a pagar).
- Não citem clientes, preços ou tamanho de mercado que não foram verificados.
- Projeto acadêmico FIAP, **sem relação com a empresa Agrosmart**. Digam isso na abertura.
- **Nunca abram o `.env`** na tela (ele tem a chave do Gemini).

## Gravação

- **Clipchamp** (já vem no Windows 11): "Gravar e criar" → "Tela e câmera". Grava com microfone e permite cortar e juntar trechos.
- Gravem em trechos curtos e juntem no editor. Errar um trecho não obriga a refazer tudo.
- Aumentem o zoom do navegador, do terminal e do VS Code (`Ctrl` + `+`).
- Publiquem no YouTube como **não listado** e coloquem o link no README.

---

## Vídeo 1 — Modelo de negócio e proposta de valor (≈3 min 15 s)

**Telas abertas antes de gravar:** [canvas.pdf](canvas.pdf) em tela cheia (ou `canvas.html` no navegador) e, para o final, o app em `http://localhost:8000` já rodando (`docker compose up -d --build`).

Dica: com o zoom do leitor de PDF, aproximem o bloco do Canvas sobre o qual estão falando.

| Tempo | Tela | Fala sugerida |
|---|---|---|
| 0:00–0:20 | Canvas inteiro | "Somos o grupo [nomes]. Este é o modelo de negócio do AgroSmart, projeto acadêmico da FIAP, sem relação com a empresa Agrosmart. Tudo que vamos mostrar no Canvas é hipótese que ainda precisa ser validada." |
| 0:20–0:45 | Canvas inteiro | "O problema: o pequeno produtor vê uma mancha na folha e leva dias até ter uma opinião técnica. Enquanto isso, a doença se espalha pelo talhão." |
| 0:45–1:20 | **Proposta de valor** | "Para o produtor, a foto vira uma triagem em segundos e, na dúvida, um agrônomo confirma. Para o agrônomo, dá para atender mais produtores e chegar à visita já sabendo o que há. Um diferencial: o sistema diz quando não sabe e pede outra foto. E ele não indica produto nem dose, porque isso é papel do agrônomo." |
| 1:20–1:45 | **Segmentos de clientes** | "Quem paga é o agrônomo autônomo ou a pequena assistência técnica. Quem usa é o pequeno produtor de tomate e batata atendido por ele. Grandes agroindústrias, bancos e seguradoras ficam fora do foco." |
| 1:45–2:05 | **Canais** e **Relacionamento** | "O produtor recebe o link do próprio agrônomo, que é o rosto do serviço. Para chegar aos agrônomos: dias de campo, extensão rural e feiras locais. Os alertas saem por e-mail." |
| 2:05–2:30 | **Fontes de receita** e **Estrutura de custos** | "A receita vem de pacotes de laudos revisados, com uma cota gratuita de triagem automática como porta de entrada. O preço ainda vai ser definido em entrevistas. O principal custo variável é a hora do agrônomo revisor; depois vêm hospedagem, chamadas à IA, desenvolvimento e aquisição de clientes. Não vendemos dados nem hardware." |
| 2:30–2:50 | **Recursos**, **Atividades** e **Parcerias** | "Os recursos-chave são o modelo de IA e os agrônomos revisores. As atividades: revisar laudos, coletar fotos de campo e retreinar o modelo. Os parceiros: assistências técnicas, cursos de agronomia e extensão rural, e o provedor de nuvem." |
| 2:50–3:15 | App: enviar uma foto em `/` e abrir `/revisao` | "E a proposta já tem um protótipo: a foto vira diagnóstico, e o agrônomo confirma ou corrige na fila de revisão. O software escala com contêineres; o que precisamos testar é quantos laudos um agrônomo consegue revisar por hora." |

Se passar de 4 min, encurtem o trecho de recursos, atividades e parcerias. Se ficar abaixo de 2 min, aprofundem a proposta de valor com um exemplo concreto (tomate com requeima, por exemplo).

---

## Vídeo 2 — Fluxo em funcionamento (opcional, ≈1 min 30 s)

Usem este vídeo se preferirem mostrar o fluxo em vídeo em vez dos prints. Ele também cobre o "script ou configuração" e o "print da aplicação rodando em contêiner".

**Preparação (antes de gravar, porque o build demora):**

```powershell
docker compose down -v
docker compose up -d --build
```

Deixem dois terminais abertos e o navegador ao lado (`Win + ←` e `Win + →`).

| Tempo | Tela | Ação e fala |
|---|---|---|
| 0:00–0:20 | VS Code: [docker-compose.yml](../../docker-compose.yml) | Mostrar os serviços `kafka`, `api`, `consumidor` e `produtor` e o volume `estado`. "Esta é a configuração: quatro serviços, Kafka em modo KRaft, e a API e o consumidor compartilhando um volume." |
| 0:20–0:30 | VS Code: [arquitetura.md](arquitetura.md) com `Ctrl+Shift+V` | Mostrar o diagrama. "Imagens classificadas e sensores entram por tópicos; o consumidor aplica as regras e publica os alertas." |
| 0:30–0:40 | Terminal 1: `docker compose ps` | "Os contêineres estão rodando." |
| 0:40–1:05 | Terminal 2: `docker compose logs -f consumidor`<br>Terminal 1: `docker compose --profile demo run --rm produtor` | "O produtor simula a entrada contínua; o consumidor recebe os lotes e dispara os alertas." |
| 1:05–1:20 | Navegador: `localhost:8000/automacao` | "Os alertas aparecem no painel, servido pelo contêiner da API." |
| 1:20–1:30 | Terminal 1: `docker compose --profile demo run --rm produtor python ferramentas/produtor_stream.py --reenviar 4` | "Reenviamos um dia inteiro e nada foi processado em dobro." |
