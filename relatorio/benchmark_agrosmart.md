# Benchmark: projeto acadêmico AgroSmart × empresa Agrosmart

**Data da análise:** 30/11/2026 · **Branch analisada:** `fase3-automacao`

> **O projeto acadêmico AgroSmart (nome dado pela faculdade) e a empresa Agrosmart são independentes e não têm relação.** Neste texto, "o projeto" é o repositório e "a empresa" é a Agrosmart.

**Marcação usada:** **[F]** fato com fonte (web) ou verificado no código (arquivo:linha) · **[I]** inferência a partir do código ou das fontes · **[O]** opinião do analista. As fontes `[S#]` estão na seção 9.

---

## 1. Resumo e veredito

### Veredito: **PARECIDO** (não é cópia, mas ainda não é claramente diferente)

| Critério para "parecido demais" | Situação hoje | Repete? |
|---|---|---|
| Mesmo problema | Sanidade vegetal, clima, irrigação e alertas. A empresa cobre clima, irrigação e alertas de condição para pragas e doenças [S2] | **Em parte** |
| Mesmo cliente | O repositório não define cliente. Os textos citam produtor, jardineiro, agrônomo e cooperativa. A empresa atende produtor, consultor, cooperativa e agroindústria [S2] | **Em parte** [I] |
| Mesma forma de resolver | Foto classificada por IA (não encontrada nas páginas da empresa) + sensores simulados com regras (parecido com a empresa) | **Em parte** |
| Mesmo modelo de receita | O projeto não tem nenhum | **Não** |

**[O]** As quatro condições não se repetem ao mesmo tempo, então não é cópia. A metade das fases 2 e 3 (painel, sensores, irrigação, alertas) se parece bastante com a BoosterPRO. A metade da fase 1 (diagnóstico por foto que sabe dizer "não sei") é o que separa.

**A Fase 4 não obriga cópia nem garante diferença.** Streaming e Docker são neutros. O Canvas decide: se for "plataforma de clima e irrigação para produtores, cooperativas e agroindústria, vendida como software", o projeto passa a repetir problema, cliente, forma e receita.

**Limite do veredito:** "não encontrei diagnóstico por foto na Agrosmart" significa que não apareceu nas páginas lidas. Não prova que a empresa não tem. E diagnóstico por foto **não é inédito**: o Plantix já faz, de graça [S14].

---

## 2. O que o projeto faz hoje

### 2.1 Branches e fases

**[F]** `git status`: limpo antes deste relatório. Branches: `fase3-automacao` (atual), `main`, e as remotas correspondentes.

| Fase | Commits | Entregou | Está na `main`? |
|---|---|---|---|
| 1 | `6451612`, `67e94fd`, `3573a88` | Diagnóstico por foto (CNN + Gemini), web, CLI, histórico, exportação, modelo treinado | Sim |
| 2 | `5b4306a` | Pipeline PySpark (RAW→Bronze→Silver→Gold), Databricks, painel analítico | Sim |
| 3 | `841dbd4` | Monitor em micro-batch, regras R1–R5, alertas, relatórios, e-mail, irrigação simulada | **Não** |
| extra | `dac5bda` | `Dockerfile` e `.dockerignore` | **Não** |
| 4 | — | Nada ainda (há só o `Dockerfile`) | — |

### 2.2 Testes

**[F]** `pytest` rodou com o que já estava instalado: **204 passaram, 0 falhas** (148 s). Rodei sem gravar cache no projeto. Os testes não carregam TensorFlow, o modelo `.keras` nem o Gemini (`testes/conftest.py`). Portanto **a inferência real não é coberta por teste**.

### 2.3 Funcionalidades

Estados: **T** = implementada e testada · **ST** = implementada sem teste · **D** = só documentada · **A** = ausente.

| # | Funcionalidade (em linguagem simples) | Onde | Estado |
|---|---|---|---|
| 1 | Reconhece 12 condições em 5 culturas numa foto (MobileNetV2) | `src/inferencia.py:42-175`, `src/rotulos.py:17`, `modelo/` | ST |
| 2 | Diz "indeterminado" quando a confiança fica abaixo de 60% | `src/inferencia.py:94`, `src/rotulos.py:17` | ST |
| 3 | Analisa qualquer planta com o Google Gemini, em formato fixo | `src/vlm.py` | ST |
| 4 | Escolhe o motor: automático, só CNN, só Gemini ou comparação | `src/diagnostico.py:18-23, 56` | ST (a rota é testada com um substituto) |
| 5 | Mostra sintomas, agente causal e manejo | `src/rotulos.py`, `src/vlm.py` | ST |
| 6 | Tela web: arrastar, clicar ou colar foto | `web/index.html`, `web/app.js:147-384` | ST |
| 7 | Guarda histórico com miniatura; reabre e apaga | `src/historico.py:93-266`, `servidor.py:174-206` | T (gravar e apagar); ST (miniatura na tela) |
| 8 | Registra análise com hash da imagem e local opcional (UF, município, propriedade, talhão) | `src/historico.py:137-204`, `servidor.py:107` | T |
| 9 | Exporta CSV e JSON | `src/exportacao.py:107-139`, `servidor.py:210` | ST |
| 10 | Classifica uma pasta pela linha de comando | `classificar_pasta.py` | ST |
| 11 | Interface Streamlit de reserva | `app.py` | ST |
| 12 | Treina o modelo no Colab | `notebooks/treino_agrosmart.ipynb` | ST |
| 13 | Gera dados simulados reprodutíveis | `ferramentas/gerar_dados_simulados.py:271` | T |
| 14 | Cria snapshot e processa em Bronze/Silver/Gold | `src/pipeline/` | T |
| 15 | Roda o pipeline no Databricks | `notebooks/pipeline_fase2_databricks.ipynb` | ST (o manifesto registra uma execução em Databricks) |
| 16 | Publica e importa o pacote processado com validação por hash | `src/pipeline/pacote.py:97-488`, `ferramentas/importar_processados.py` | T |
| 17 | Painel analítico com filtros, gráficos e qualidade dos dados | `src/analitica.py:371`, `src/analitica_operacional.py`, `web/dashboard.*` | T (API); ST (gráficos na tela) |
| 18 | Lê só o que é novo na pasta monitorada (checkpoint e deduplicação) | `src/automacao/ingestao.py:189-344`, `motor.py:220-373` | T |
| 19 | R1: alerta se mais de 30% das análises de 7 dias estão doentes | `src/automacao/regras.py:156` | T |
| 20 | R2: plano de controle se o problema aparece 3 dias seguidos | `regras.py:192` | T |
| 21 | R3: liga e desliga irrigação (**simulada**) | `regras.py:230`, `acoes.py:158` | T |
| 22 | R4: avisa clima favorável à requeima | `regras.py:278` | T |
| 23 | R5: avisa pragas na armadilha, cruzando com laudos | `regras.py:308` | T |
| 24 | Gera arquivo de alerta, relatório e e-mail (`.eml` ou SMTP) | `src/automacao/acoes.py:85-307` | T |
| 25 | Painel de automação, atualizado a cada 3 s | `src/automacao/painel.py:65`, `web/automacao.js:12` | T (API); ST (tela) |
| 26 | Imagem Docker do servidor | `Dockerfile` | ST (não construí a imagem) |
| 27 | Medir acurácia em foto de campo (`dados/campo/`) | `dados/LEIA-ME.md`, relatório da fase 1 | **D** (a pasta não existe) |
| 28 | Streaming com broker (Kafka, NiFi etc.) | — | A |
| 29 | `docker-compose.yml` | — | A |
| 30 | Business Model Canvas | — | A |
| 31 | Login, permissões, limite de upload, política de privacidade | — | A |
| 32 | Sensores físicos, satélite, previsão do tempo, aplicativo de celular | — | A |

### 2.4 Fluxo do usuário

1. Abre `http://localhost:8000` e envia a foto de uma folha; o local é opcional.
2. O CNN responde. Se ficar abaixo de 60% no modo automático, a foto vai ao Gemini.
3. Vê condição, diagnóstico, sintomas e manejo. O laudo é salvo no histórico.
4. Pode exportar CSV ou JSON.
5. Em `/dashboard`, vê indicadores das análises reais (ao vivo) ou simuladas (pacote do pipeline).
6. Em `/automacao`, vê alertas e ações geradas pelo monitor a partir da pasta `dados/entrada/`.

**[I] Lacuna importante:** a foto enviada na tela entra no painel analítico, mas **não** entra sozinha na pasta monitorada da fase 3. Na demonstração, a automação é alimentada pelo gerador (`ferramentas/gerar_dados_fase3.py`). O ciclo "foto → alerta" não está fechado no uso real.

### 2.5 Tecnologias

Python 3.12 · TensorFlow/Keras · Google Gemini · FastAPI/Uvicorn · Pydantic · Pillow · NumPy/pandas · SQLite · PySpark 3.5 e Databricks · HTML/CSS/JS sem framework · pytest · Docker.

### 2.6 Arquivos grandes (só registrados)

| Arquivo | Tamanho | Para que serve |
|---|---|---|
| `modelo/agrosmart_mobilenetv2.keras` | 22,0 MB | Pesos do CNN |
| `entrega/…_fase1_atividade.zip` | 9,2 MB | Pacote entregue na fase 1 |
| `docs/fase3/AgroSmart_Fase3_Documento.pdf` | 3,2 MB | Documento da fase 3 |
| `docs/amostras_treino.png` | 2,5 MB | Amostras do treino |
| `docs/fase3/evidencias/capturas/` (9 PNG) | 0,1–1,4 MB cada | Prints da automação |
| `dados/processados/` (3 execuções) | cerca de 3 MB cada | Dados que o painel lê |
| `dados/simulados/laudos_simulados.jsonl` | 1,4 MB | Dados de demonstração |
| `dados/exemplos/` (12 JPG) | 9–21 KB cada | Uma foto por classe |
| `relatorio/imagens/` (8 JPG) | 29–92 KB cada | Figuras do relatório |

### 2.7 Arquitetura atual

```mermaid
flowchart LR
  U[Usuário no navegador] -->|foto| API[servidor.py FastAPI]
  CLI[classificar_pasta.py] --> D
  API --> D[diagnostico.py]
  D --> CNN[CNN MobileNetV2 local]
  D -->|abaixo de 60% ou a pedido| G[(Google Gemini, externo)]
  API --> H[(SQLite historico.db)]

  SIM[Gerador de dados simulados] --> RAW[Snapshot RAW]
  H --> RAW
  RAW --> SP[PySpark ou Databricks<br/>Bronze, Silver, Gold] --> PK[Pacote processado]
  PK --> AN[analitica.py]
  H -->|ao vivo| AN
  AN --> DB[/dashboard/]

  GEN[Gerador fase 3<br/>laudos e sensores simulados] --> IN[Pasta dados/entrada]
  IN --> MON[Monitor micro-batch]
  MON --> R[Regras R1 a R5]
  R --> EST[(SQLite estado.db)]
  EST --> AC[Alerta, relatório, e-mail,<br/>irrigação simulada]
  EST --> PA[/automacao/]
```

---

## 3. Proposta de valor (reconstruída do repositório)

| Item | Conteúdo | Base |
|---|---|---|
| Problema | Há muito mais talhões do que agrônomos para visitá-los; entre ver a mancha e ter opinião técnica passam dias | **[F]** é o que diz a seção 8 do relatório da fase 1; o repositório não traz dado que comprove |
| Para quem | Produtor rural (também jardineiro), agrônomo e cooperativa | **[F]** `src/vlm.py` (instruções), `acoes.py:185` (e-mail ao agrônomo), relatório da fase 1. **[I]** nenhum é definido como cliente principal |
| Dor | Doença que se espalha antes de ser reconhecida; aplicação de defensivo desnecessária | **[F]** relatório da fase 1, 8.2 · **[I]** sem validação com usuários |
| Ganho | Triagem em segundos, histórico com foto, alerta e relatório automáticos | **[F]** código |
| Diferenciais | Dois motores; abstenção explícita; confiança do Gemini nunca vira número; sem recomendar produto ou dose; dados reais e simulados sempre separados; CNN roda offline | **[F]** `src/tipos.py`, `src/vlm.py`, `src/analitica.py` · **[O]** são bons diferenciais de engenharia, ainda não de negócio |

**O que a evidência não sustenta:** 97,07% de acurácia vale para 2.151 imagens do PlantVillage, folhas em fundo de laboratório (`docs/metricas.json`). **Não há medida em campo.**

---

## 4. A Agrosmart real

### 4.1 Opera? Com qual nome?

- **[F]** Opera com a marca **Agrosmart**. Reportagem de 20/01/2026 a trata no presente [S9].
- **[F]** Comprou a argentina **BoosterAgro** (100%, valor não divulgado) [S10]. Fontes vistas apenas em resumo de busca divergem sobre a data (março ou abril de 2021) [S16].
- **[F]** Fusão ou aquisição **da** Agrosmart por terceiros: **dado não encontrado** nas buscas feitas.
- **[F]** Fundação em 2014 [S4][S9].

### 4.2 Produtos e funcionalidades

| Produto | O que faz | Fonte |
|---|---|---|
| **BoosterAGRO** (app gratuito) | Comparador de previsões, mapa de chuva colaborativo, momento de pulverização, imagens NDVI por satélite, informação colaborativa; funciona offline | [S2][S8] |
| **BoosterPRO** (inteligência climática) | Previsão por fazenda, manejo de irrigação, alertas (de geada a condições para pragas e doenças), telemetria de sensores, caderno de campo digital, relatórios gerenciais, conectividade via satélite | [S2] |
| **Agrosmart Nexus** (empresas) | Sensores + dados de produtores, modelos preditivos (doenças, rendimento, irrigação, clima), mapas de solo, score de risco de produtores, pegada de carbono | [S5][S6] |
| **Plataforma ESG (MRV)** | Monitoramento, reporte e verificação na cadeia de valor; coleta offline com geolocalização e fotos | [S3] |

### 4.3 Público e segmentos

**[F]** Produtores, consultores, cooperativas, grupos agrícolas, agroindústrias e bens de consumo [S1][S2]; indústrias de alimentos, tradings e financeiros [S5]; seguradoras e bancos no serviço ESG [S9].

### 4.4 Tecnologias

- **[F]** Sensores de solo e clima [S9][S11]; "+ 8 mil sensores" [S6]; fabricação de hardware com a Positivo Tecnologia [S11].
- **[F]** Satélite (NDVI) e drones [S8][S11]; previsão do tempo [S2].
- **[F]** IA e machine learning para interpolar dados climáticos e simular [S6].
- **Visão computacional para diagnosticar doença ou praga por foto: dado não encontrado** nas páginas lidas.

### 4.5 Modelo de negócio, canais, parcerias e preços

- **[F]** BoosterAGRO é gratuito [S1][S8]. BoosterPRO, Nexus e ESG são contratados por contato (WhatsApp, formulário, demonstração) [S1][S2][S3][S5].
- **Preços: dado não encontrado.** Forma de cobrança (assinatura, por hectare, contrato): **dado não encontrado**. Faturamento não é divulgado [S9].
- **[I]** O padrão é de app gratuito somado a produtos pagos para produtor profissional e empresas.
- **[F]** Clientes: Cargill e Coca-Cola [S11]; logos de Cargill, LDC, Frooty, AB InBev, Nestlé, BASF e Sucafina [S5]; casos Frooty, BAT e Nestlé [S3]. Logo em página não confirma contrato atual.
- **[F]** Parcerias: Positivo (hardware) e Bradesco (teste de crédito com dados climáticos) [S11]; logos de Lavoro, Vivo, reNature, Rain Bird e Future Carbon [S4].
- **[F]** Canal observado: relatórios diários por WhatsApp a um cliente [S9].
- **[F]** Investimento: SP Ventures, US$ 368 mil (2016) e mais US$ 1,3 milhão (2018) [S9]; Série A de US$ 5,8 milhões (2019) [S11].

### 4.6 Presença e números públicos

| Número | Ano / data da fonte | Fonte |
|---|---|---|
| Mais de 100 mil produtores em 9 países; mais de 90 culturas; mais de 48 milhões de hectares; cerca de 40 funcionários | Reportagem de jan/2026 | [S9] |
| "+100 mil produtores, +9 países, +90 culturas, +48M ha" | Site, sem data (rodapé 2023) | [S1][S4] |
| "+5 países, +80 culturas, +38M ha" | Mesma época, outra página | [S2] |
| "+90 mil produtores, +85 culturas, +40M ha" | Idem | [S5] |
| Escritórios no Brasil, Paraguai, Argentina e EUA | Site, sem data | [S1] |

**[I]** As próprias páginas da empresa divergem entre si; os números não são auditados. **Market share: dado não encontrado.**

---

## 5. Benchmark: igual e diferente

| Dimensão | Projeto acadêmico | Agrosmart real | Veredito | Evidência |
|---|---|---|---|---|
| Problema | Sanidade por foto; alertas de clima, pragas e irrigação | Clima, irrigação, risco, ESG | Parecido | `regras.py`; [S1][S2] |
| Público | Indefinido (produtor, agrônomo, cooperativa) | Produtor a grande empresa | Parecido | relatório fase 1; [S2][S5] |
| Coleta de dados | Foto + formulário opcional; sensores **simulados** | Sensores, satélite, previsão, dados de produtores, caderno de campo | Parecido na intenção, diferente na prática | `gerar_dados_fase3.py`; [S3][S5] |
| Sensores e IoT | Só simulados | Reais, "+8 mil" | Diferente (projeto é muito menor) | [S6][S11] |
| Imagens e visão computacional | CNN + Gemini em foto de folha | NDVI por satélite; diagnóstico por foto não encontrado | **Diferente** | `src/inferencia.py`, `src/vlm.py`; [S8] |
| Alertas | R1–R5, arquivo e e-mail | Personalizados: geada, condições para pragas e doenças | **Parecido** | [S2] |
| Recomendações | Manejo por diagnóstico; irrigação | Irrigação, pulverização, ESG | Parecido em irrigação; diferente no manejo por foto | `acoes.py`; [S2][S8] |
| Dashboard e app | Web, sem app nativo | Plataforma web e apps | Parecido | [S1][S8] |
| Tempo real | Micro-batch de 5 s; tela a cada 3 s | Telemetria automática; dados climáticos em tempo real | Parecido na ideia | `monitor_fase3.py`; [S2][S6] |
| Integrações | Gemini, SMTP, Databricks; sem API pública documentada para terceiros | API: dado não encontrado; estação/sensores de vários modelos | Não comparável | [S2] |
| Infraestrutura | Local + `Dockerfile`; SQLite | AWS ou Google Cloud nos EUA, segundo a política de privacidade de abril/2022 | Diferente em porte | [S7] |
| Segurança | Validação de entrada e de pacote; **sem autenticação** | Política com LGPD, criptografia em armazenamento, encarregado | Diferente (o projeto está atrás) | `servidor.py`; [S7] |
| Modelo de negócio | Nenhum | App grátis + produtos por contato | Diferente (por ausência) | [S1][S8] |
| Canais | Nenhum | Site, WhatsApp, lojas de app | Diferente (por ausência) | [S1][S9] |
| Escala | Protótipo; 1.157 análises **simuladas** | Declara +100 mil produtores | Diferente | `docs/fase2_dados_e_execucao.md`; [S9] |

### O que é feito de igual

1. Monitorar a lavoura e **alertar sobre condições favoráveis a pragas e doenças** (R4 é isso).
2. **Manejo de irrigação** a partir de umidade do solo e chuva (R3).
3. **Painel** com indicadores por localidade e cultura, e relatórios.
4. Alerta que chega ao responsável com uma recomendação.

### O que é diferente

1. **Diagnóstico por foto de folha**, com abstenção e segundo motor.
2. **Cruzamento laudo de imagem × clima/armadilha** (R1, R2, R5). Não encontrei descrição disso nas páginas lidas; não afirmo que a empresa não faça.
3. Porte: protótipo com dados simulados, sem hardware, satélite ou previsão.
4. Sem segmento ESG/corporativo, crédito ou carbono.

---

## 6. Fase 4: inovação ou cópia

| Requisito | O que já existe | O que falta | Efeito na semelhança | Por quê |
|---|---|---|---|---|
| **1. Streaming** | Gerador contínuo (`--continuo`), micro-batch com checkpoint e deduplicação, painel que se atualiza | Broker ou ferramenta de fluxo, produtor e consumidor, configuração (`.yml`/`.json`), diagrama, prints/vídeo, eventos de imagem classificada | **Não altera** pela ferramenta. **Aproxima** se o fluxo for só de sensores. **Afasta** se o fluxo for de fotos → laudo → revisão → alerta | Kafka é ferramenta comum. O que define é o dado que passa; telemetria de sensores é produto da empresa [S2] |
| **2. Docker** | `Dockerfile` (usuário sem root, `tensorflow-cpu`) e `.dockerignore` | `docker-compose.yml`, serviço do monitor e do broker, volumes, print, explicação | **Não altera** | Empacotamento não muda problema, cliente nem receita |
| **3. Canvas e vídeo** | Nada. Há ideias soltas na seção 8 do relatório da fase 1 | Os 9 blocos, vídeo de 2 a 4 min | **Decisivo** | É onde cliente e receita são escolhidos |
| **Classificação visual mais precisa** | 97,07% no PlantVillage, 12 classes | Medida em foto de campo, melhoria comprovada antes × depois | **Afasta** da Agrosmart; **aproxima** de apps como o Plantix [S14] | Não encontrei diagnóstico por foto na empresa; no mercado ele existe |
| **Segurança e confiabilidade** | Validação de UF e imagem, SQL parametrizado, bloqueio de caminho malicioso, hashes, publicação atômica, retentativa de ação, `.env` fora do Git, testes | Autenticação, perfis, limite de tamanho de upload, HTTPS, consentimento para envio ao Gemini, auditoria, backup | **Não altera** | É requisito básico de qualquer produto |
| **Modelo de negócio validado** | Nada | Entrevistas, hipóteses testadas, evidência de interesse, custos | **Depende** | Copiar "app grátis + plataforma paga" aproxima; cobrar por outra unidade, de outro cliente, afasta |

**[O] Observações práticas**

- A pasta monitorada talvez já conte como "qualquer outra [ferramenta] que simule o fluxo", mas é arriscado: o `README.md` diz que não usa Kafka e a fase 3 se define como micro-batch. Use um broker ou confirme com o professor.
- "Validado" pede evidência externa. Um Canvas preenchido só pela equipe é hipótese.

---

## 7. O que fazer de diferente

Ordenado por diferencial ÷ esforço. Estimativas para 3 a 5 alunos: **P** = até 1 semana, **M** = 2 a 3 semanas, **G** = mais de 3 semanas. **[O]** em todo o plano.

### 7.1 Reposicionar: triagem de doença por foto, revisada por agrônomo — **P**

- **Mudar:** novo `docs/fase4/canvas.md`; `README.md`; textos de `web/index.html`; aviso de que não há relação com a empresa Agrosmart; nome comercial próprio no Canvas.
- **Foco:** pequeno produtor de hortaliças (começar por tomate e batata, que já estão no modelo e na R4) e o agrônomo autônomo ou de assistência técnica que o atende. Clima e irrigação viram apoio, não produto.
- **Por que difere:** a empresa se apresenta como inteligência climática e ESG para um leque que vai até tradings e financeiros [S1][S5]. Consultor também é público dela [S2], então a diferença precisa vir do **conjunto** problema + forma + receita, não só do cliente.
- **Requisito:** Canvas.
- **No vídeo:** uma frase de posicionamento e um quadro "não vendemos clima nem hardware".

### 7.2 Laudo revisado por agrônomo (o humano no circuito) — **M**

- **Mudar:** `src/historico.py` (tabela de revisão), `servidor.py` (rotas de fila e confirmação), nova `web/revisao.html`/`.js`, `src/pipeline/contratos.py` (nova versão do schema), `testes/`.
- **O que faz:** laudo indeterminado ou grave entra numa fila; o agrônomo confirma, corrige ou pede outra foto; o produtor vê o selo "revisado". As correções viram dados de campo rotulados.
- **Por que difere:** não encontrei nas páginas lidas um fluxo de revisão de laudo de imagem [S1–S6]. O FAO descreve o Plantix como diagnóstico automático com sugestão de tratamento [S14]. Não é prova de ineditismo.
- **Requisito:** streaming (evento `laudo_revisado`), Canvas (receita e atividade-chave) e confiabilidade.
- **No vídeo:** foto ambígua → fila → correção → alerta atualizado.

### 7.3 Streaming centrado na imagem, fechando o ciclo foto → alerta — **M**

- **Mudar:** novo `src/streaming/` (produtor e consumidor), `servidor.py` publica cada laudo, `src/automacao/ingestao.py` e `motor.py` consomem do broker reaproveitando validação e deduplicação, `docker-compose.yml` (broker, api, monitor), `requirements.txt`, `docs/fase4/pipeline.md`.
- **Tópicos sugeridos:** `fotos.recebidas` → `laudos.emitidos` → `laudos.revisao` → `alertas`. Sensores simulados em tópico secundário. Mandar pelo tópico a referência da imagem, não os bytes.
- **Por que difere:** o evento principal é o diagnóstico visual, não telemetria de sensor [S2].
- **Requisito:** streaming e Docker.
- **No vídeo:** enviar uma foto na tela e mostrar a mensagem passando pelos tópicos até virar alerta; derrubar o consumidor, religar e mostrar que nada duplica.

### 7.4 Precisão provada em campo e "tire outra foto" — **M** (G se retreinar com muitas fotos)

- **Mudar:** criar `dados/campo/` com fotos e gabarito, novo script em `ferramentas/`, `notebooks/treino_agrosmart.ipynb`, `docs/metricas.json`, `src/inferencia.py` (limiar e checagem de qualidade da foto).
- **O que faz:** mede PlantVillage × campo, mostra quantos casos o modelo recusa e quanto acerta nos que aceita.
- **Por que difere:** diagnóstico por foto não encontrado na empresa. Frente a outros apps, o diferencial possível é **publicar o erro e a recusa**.
- **Requisito:** introdução (classificação mais precisa); sustenta o Canvas.
- **No vídeo:** tabela antes × depois, inclusive o que piorou. Fotos de 10 a 15 plantas (meta atual de `dados/LEIA-ME.md`) é pouco para conclusão estatística; diga isso.

### 7.5 Modo propriedade sem internet, em contêiner — **P/M**

- **Mudar:** `docker-compose.yml` (perfil offline, volume para o SQLite), `src/diagnostico.py` (fila para enviar depois), `Dockerfile`, `.dockerignore`.
- **Por que difere:** o BoosterAGRO já informa funcionar offline [S2], então offline sozinho **não** diferencia. O recorte é diagnosticar a foto no local, sem enviá-la para fora.
- **Requisito:** Docker.
- **No vídeo:** desligar a rede e classificar uma foto.

### 7.6 Fazer junto, mas sem vender como diferencial: segurança — **P/M**

Login simples com perfis, proteger `DELETE /api/historico`, limitar upload, consentimento antes de enviar foto ao Gemini, texto de privacidade. Arquivos: `servidor.py`, `web/`, `testes/`. Atende confiabilidade; não muda a semelhança.

**O que evitar:** investir em irrigação, previsão do tempo, NDVI, sensores físicos, ESG, carbono ou score de crédito. São áreas onde a empresa já aparece [S2][S3][S5][S11].

### 7.7 Canvas sugerido (tudo é hipótese até validar)

| Bloco | Como preencher | Evitar (repete a empresa) |
|---|---|---|
| Segmentos de clientes | Usuário: pequeno produtor de tomate e batata. Pagante: agrônomo autônomo ou pequena empresa de assistência técnica | Agroindústrias, tradings, bancos, seguradoras |
| Proposta de valor | "Foto vira triagem em segundos e, quando há dúvida, um agrônomo confirma. O sistema diz quando não sabe." | "Inteligência climática", "economize água e energia" |
| Canais | Link web enviado pelo próprio agrônomo; feiras locais, extensão rural | Venda corporativa com demonstração |
| Relacionamento | O agrônomo é a face do serviço; fila com prazo de resposta | Plataforma de autoatendimento como centro |
| Fontes de receita | **Pacote de laudos revisados** pago pelo agrônomo ou cobrado por ele do produtor; triagem automática com cota gratuita | App grátis + licença de plataforma; MRV/ESG; venda de dados |
| Recursos-chave | Modelo, banco de fotos de campo rotuladas com consentimento, agrônomos revisores | Rede de sensores própria |
| Atividades-chave | Revisar laudos, coletar e rotular, medir erro, retreinar | Instalar e manter hardware |
| Parcerias-chave | Assistência técnica, curso de agronomia ou extensão para validar | Fabricante de sensores, grandes compradores |
| Estrutura de custos | Hospedagem, API do generalista, hora do agrônomo revisor, suporte, aquisição de clientes | — |

**Para chamar de "validado"** (sugestão de roteiro, ainda não feito): entrevistar cerca de 5 agrônomos e 5 produtores; registrar se o problema ocorre, o que usam hoje e se pagariam, e quanto; testar o protótipo com fotos deles; anotar o que foi refutado. Não coloque preço ou tamanho de mercado no Canvas sem fonte.

**Roteiro do vídeo (3 min):** problema (30 s) → cliente e pagante (30 s) → demonstração foto → recusa → revisão (60 s) → receita e custos (40 s) → o que validamos e o que falta (20 s).

---

## 8. Riscos

### 8.1 Nome

- **[F]** A empresa usa a marca "Agrosmart" no mesmo setor, e o projeto usa "AgroSmart" para software agrícola [S1].
- **[F]** A Lei 9.279/1996 diz que a propriedade da marca se adquire pelo registro (art. 129). Ela veda registrar imitação de marca alheia registrada para produto semelhante, capaz de causar confusão (art. 124, XIX), e de elemento característico de nome de empresa de terceiros (art. 124, V) [S13]. É paráfrase; confira o texto na fonte.
- **Registro da marca "Agrosmart" no INPI (titular, classe, situação): dado não encontrado.** A busca não consultou a base do INPI; isso não indica que não exista.
- **[O]** O risco de confusão para um negócio é **alto**: mesmo nome (muda só a maiúscula), mesmo setor, funções sobrepostas. Mantenha "AgroSmart" apenas como nome acadêmico, com aviso de não vínculo; adote outro nome no Canvas; consulte o INPI e um profissional de marcas. Isto não é parecer jurídico.
- **[I]** O risco já existe se o app for hospedado publicamente (o `Dockerfile` mira Hugging Face Spaces) e quando o e-mail sai com remetente "AgroSmart" (`acoes.py`).

### 8.2 Técnicos e de segurança (verificados no código)

| Risco | Onde |
|---|---|
| Sem autenticação: quem acessar pode ver, exportar e **apagar todo o histórico** | `servidor.py:174-232` |
| O contêiner escuta publicamente (`--publico`) | `Dockerfile` |
| Upload sem limite de tamanho (pode esgotar memória) | `servidor.py:132` |
| Erro interno devolve o texto da exceção ao cliente | `servidor.py` (rota `/api/analisar`) |
| Foto do usuário vai a serviço externo (Gemini) no modo automático, sem pedir consentimento na tela [I] | `src/diagnostico.py`, `src/vlm.py` |
| Contêiner sem volume: o histórico se perde ao recriar | `Dockerfile` |
| `.dockerignore` não exclui `dados/entrada/`, `dados/fase3/` nem `.env.local` | `.dockerignore` |

### 8.3 De projeto e entrega

- A fase 3 e o `Dockerfile` **não estão na `main`**.
- A acurácia em campo não foi medida; apresentar 97% como desempenho real seria enganoso.
- Sensores, irrigação e a maior parte do painel usam dados simulados. Diga isso no vídeo.
- A equipe pode querer fazer tudo da seção 7; faça 7.1 a 7.3 primeiro.

---

## 9. Fontes e limitações

Acesso em 30/11/2026.

| ID | Título | Site | Data | Link |
|---|---|---|---|---|
| S1 | Transitioning Food Systems \| Agrosmart | agrosmart.com.br | sem data (rodapé 2023) | https://agrosmart.com.br/ |
| S2 | BoosterPRO \| Monitoramento climático e Manejo de irrigação | agrosmart.com.br | sem data (2023) | https://agrosmart.com.br/boosterpro/ |
| S3 | Agrosmart \| Soluções ESG para o agro | agrosmart.com.br | sem data (2023) | https://agrosmart.com.br/esg-mrv/ |
| S4 | Agrosmart Sobre [PT] | agrosmart.com.br | sem data (2023) | https://agrosmart.com.br/sobre/ |
| S5 | Agrosmart Nexus - Plataforma de insights | agrosmart.com.br | sem data (2023) | https://agrosmart.com.br/nexus-pt/ |
| S6 | Nexus: inteligência climática | agrosmart.com.br | sem data (2023) | https://agrosmart.com.br/nexus-pt/inteligencia-climatica/ |
| S7 | Política de Privacidade | agrosmart.com.br | atualizada em abril/2022 | https://agrosmart.com.br/politica-de-privacidade/ |
| S8 | Booster AGRO | boosteragro.com | sem data (rodapé 2022) | https://boosteragro.com/ |
| S9 | The Next Generation of Agtech in Brazil | Americas Quarterly | 20/01/2026 | https://www.americasquarterly.org/article/the-next-generation-of-agtech-in-brazil/ |
| S10 | Para ganhar América Latina, Agrosmart compra startup argentina BoosterAgro | Exame | data não exibida | https://exame.com/negocios/para-ganhar-america-latina-agrosmart-compra-startup-argentina-boosteragro/ |
| S11 | Brazil's Agrosmart wants to save the planet — one farm at a time | Global Venturing | 13/04/2023 | https://globalventuring.com/corporate/industrial/agrosmart-digital-farming/ |
| S12 | Agrosmart: Soluções de Agricultura Inteligente para o Clima (diretório, baixa confiabilidade; não usado como base de afirmações) | AgTecher | data não exibida | https://agtecher.com/pt/software/agrosmart/ |
| S13 | Lei nº 9.279/1996 | Planalto | 14/05/1996 | https://www.planalto.gov.br/ccivil_03/leis/l9279.htm |
| S14 | Plantix Crop Doctor | FAO AgriTech Observatory | sem data (© 2026) | https://agritechobservatory.review.fao.org/en/plantix-crop-doctor |
| S15 | BoosterAGRO (só resumo de busca; a página não carregou) | Google Play | 30/10/2026 segundo o resumo | https://play.google.com/store/apps/details?id=com.boosteragtech.boosteragro |
| S16 | Negócios em toda a cadeia produtiva do agro (só resumo de busca) | Agrimídia | 30/07/2021 (pela URL) | https://agrimidia.com.br/agronegocio/2021/07/30/negocios-em-toda-a-cadeia-produtiva-do-agro/ |

S15 (resumo de busca) menciona gestão de alertas de pragas e doenças no BoosterAGRO, sem citar identificação por foto.

### Limitações

- **Não acessadas:** AgFunderNews, WEF e Portal Fusões & Aquisições (bloqueio 403), site pessoal da CEO (certificado expirado), marketplace da TIM (endereço não resolveu), páginas das lojas de app (não carregaram).
- Não li todas as subpáginas do site, o blog nem as plataformas com login. Não testei nenhum produto da empresa. A ausência de uma função aqui não prova que ela não exista.
- O site oficial parece de 2023; produtos podem ter mudado.
- Não encontrei: preços, faturamento, market share, registro de marca, aquisição da empresa por terceiros.
- Lei 9.279: os artigos citados vieram de resumo automático da página.
- **Repositório:** não construí a imagem Docker, não subi o servidor, não rodei inferência real nem Gemini, não abri o `.env`. Li por amostragem os documentos longos, os notebooks e o CSS, e não inspecionei visualmente as imagens e o PDF.
