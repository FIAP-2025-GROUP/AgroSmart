# AgroSmart — Entrega da Fase 4

> **Esta é a entrega da Fase 4** (streaming com Apache Kafka, contêineres com Docker e modelo de negócio).
> As Fases 1, 2 e 3 continuam no repositório e são descritas mais abaixo, porque a Fase 4 é construída
> sobre elas.
>
> Projeto acadêmico FIAP. Não tem relação com a empresa Agrosmart.

Imagens classificadas e leituras de sensores (simuladas) passam por tópicos **Kafka**. O consumidor aplica
as regras R1 a R5 da Fase 3, dispara as ações e publica os alertas. Um agrônomo revisa os laudos duvidosos
em `/revisao`, e a decisão volta pelo Kafka. Tudo sobe com um único `docker compose`.

---

## Fase 4 — Como rodar (passo a passo para o professor)

Não é preciso instalar Python, Java nem Kafka na máquina: tudo roda em contêiner.

### 1. Pré-requisitos

- **Docker Desktop** (Windows ou macOS) ou Docker Engine com o plugin **Compose v2** (Linux).
  Abra o Docker Desktop e espere ele indicar que está rodando antes de continuar.
- Cerca de **5 GB livres** em disco (imagem do Python com TensorFlow e imagem do Kafka).
- **Internet** na primeira execução, para baixar as imagens e as dependências.
- Porta **8000** livre (se estiver ocupada, veja o item 9).

Confira a instalação:

```bash
docker --version
docker compose version
```

### 2. Abrir o projeto

Descompacte o `.zip` da entrega (ou clone o repositório) e abra um terminal **na pasta do projeto**, a que
contém o `docker-compose.yml`. Todos os comandos abaixo são executados dali.

### 3. Configuração (opcional)

O projeto roda **sem nenhuma configuração**. O motor de diagnóstico especializado (CNN) já vem treinado
em `modelo/` e funciona offline. Só crie o `.env` se quiser usar o motor generalista (Gemini) ou o login:

```bash
copy .env.example .env        # Windows (no Linux/macOS: cp .env.example .env)
```

No `.env`, preencha só o que for usar:

```
GEMINI_API_KEY=AIza...                 # chave gratuita em https://aistudio.google.com/apikey
AGROSMART_SENHA=...                    # liga o login (usuário: produtor)
AGROSMART_SENHA_AGRONOMO=...           # senha do usuário agronomo (revisar laudos e apagar histórico)
```

O `docker compose` lê o `.env` sozinho. Sem senha definida, o app fica aberto, o que basta para uso local.

### 4. Subir os contêineres

```bash
docker compose up -d --build
```

A **primeira** execução leva de 5 a 10 minutos (baixa a imagem do Python, o TensorFlow e o Kafka). As
seguintes levam segundos. Sobem três serviços: `kafka`, `api` e `consumidor`.

Confira se estão no ar (o `kafka` precisa aparecer como `healthy`):

```bash
docker compose ps
```

### 5. Testar o diagnóstico em contêiner

Abra <http://localhost:8000>, arraste uma foto da pasta `dados/exemplos/` (por exemplo
`tomate_requeima.jpg`) e veja o laudo. O laudo é gravado no histórico e publicado no tópico
`agrosmart.imagens.classificadas`.

### 6. Gerar a entrada contínua de dados (streaming)

Num **segundo terminal**, acompanhe o consumidor processando as mensagens:

```bash
docker compose logs -f consumidor
```

No primeiro terminal, rode o produtor de demonstração. Ele classifica com o CNN as 12 fotos de
`dados/exemplos/` e depois publica um cenário simulado de 7 dias de laudos e sensores. Leva cerca de
2 minutos:

```bash
docker compose --profile demo run --rm produtor
```

No log do consumidor aparecem os micro-batches, os alertas (`[ALERTA n] R1...`) e as ações executadas
(arquivo de alerta, relatório de intervenção, e-mail simulado e irrigação).

### 7. Ver os resultados nos painéis

| Endereço | O que mostra |
|---|---|
| <http://localhost:8000> | Diagnóstico de fotos (Fase 1), agora servido pelo contêiner |
| <http://localhost:8000/automacao> | Alertas, ações e irrigação alimentados pelo Kafka (regras R1 a R5) |
| <http://localhost:8000/revisao> | Fila de laudos duvidosos para o agrônomo confirmar, corrigir ou pedir nova foto |
| <http://localhost:8000/dashboard> | Painel analítico (Fase 2) |

A fila da `/revisao` recebe os laudos **doentes** ou **indeterminados** enviados pela tela (por isso o
item 5 usa uma foto de planta doente). Confirme ou corrija um laudo: a decisão é publicada em `agrosmart.laudos.revisados` e
aparece no log do consumidor.

### 8. Provar que nada é processado em dobro

Reenvie um dia inteiro do cenário. O consumidor recebe as mensagens, mas as descarta como
"já processada(s)" e não gera alerta repetido:

```bash
docker compose --profile demo run --rm produtor python ferramentas/produtor_stream.py --reenviar 4
```

### 9. Problemas comuns

| Sintoma | O que fazer |
|---|---|
| `port is already allocated` na porta 8000 | Coloque `AGROSMART_PORTA=8090` no `.env` (ou rode `$env:AGROSMART_PORTA=8090` no PowerShell antes do comando) e abra <http://localhost:8090> |
| `Cannot connect to the Docker daemon` / `error during connect` | O Docker Desktop não está aberto. Abra-o e espere iniciar |
| `api` ou `consumidor` não sobem | Espere o `kafka` ficar `healthy` (até 2 minutos) e veja `docker compose logs api` |
| Produtor diz "O broker está no ar?" | Rode antes o `docker compose up -d` do item 4 |
| Motor generalista indisponível | Esperado sem `GEMINI_API_KEY`. O CNN e todo o streaming funcionam sem ela |

### 10. Desligar

```bash
docker compose down        # para tudo e mantém o histórico (volume "estado")
docker compose down -v     # para tudo e apaga também o histórico e o estado das regras
```

### Testes automatizados (opcional, sem Docker)

Exigem Python 3.12 (veja [Requisitos](#requisitos) na seção da Fase 1). O Kafka é simulado nos testes:

```bash
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest testes\test_fase4.py
```

Mais detalhes da arquitetura, garantias e limites em [docs/fase4/arquitetura.md](docs/fase4/arquitetura.md).

---

## Entregáveis da Fase 4

**1. Pipeline de dados com streaming (Apache Kafka)**

| Artefato pedido | Onde está |
|---|---|
| Diagrama do pipeline | [docs/fase4/arquitetura.md](docs/fase4/arquitetura.md) (seção 1) · imagem: `docs/fase4/diagrama_pipeline.png` *(a gerar)* |
| Prints ou vídeo do fluxo | [docs/fase4/evidencias/](docs/fase4/evidencias/): `02_automacao_kafka.png`, `consumidor.log` e `offsets_topicos.txt` · vídeo do fluxo (opcional): *[link]* |
| Script e configuração | [docker-compose.yml](docker-compose.yml), [ferramentas/produtor_stream.py](ferramentas/produtor_stream.py), [ferramentas/consumidor_stream.py](ferramentas/consumidor_stream.py) e [src/streaming/](src/streaming/) (tópicos e publicação) |

Tópicos: `agrosmart.imagens.classificadas`, `agrosmart.sensores.leituras`, `agrosmart.laudos.revisados` e `agrosmart.alertas`.
Sensores e irrigação são **simulados**.

**2. Containerização (Docker)**

| Artefato pedido | Onde está |
|---|---|
| `docker-compose.yml` funcional | [docker-compose.yml](docker-compose.yml) e [Dockerfile](Dockerfile) |
| Print da aplicação em contêiner | [docs/fase4/evidencias/](docs/fase4/evidencias/): `01_diagnostico_em_conteiner.png` e `docker_compose_ps.txt` |
| Explicação da arquitetura | [docs/fase4/arquitetura.md](docs/fase4/arquitetura.md) (seção 2) |

| Serviço | Imagem | Papel |
|---|---|---|
| `kafka` | `apache/kafka:3.9.1` | Broker em modo KRaft |
| `api` | `agrosmart:fase4` | Diagnóstico, painéis e revisão, em `127.0.0.1:8000` |
| `consumidor` | `agrosmart:fase4` | Lê os tópicos, aplica as regras R1 a R5 e publica os alertas |
| `produtor` | `agrosmart:fase4` (perfil `demo`) | Simula a entrada contínua de dados |

A `api` e o `consumidor` compartilham o volume `estado` (histórico SQLite e estado das regras).

**3. Modelo de negócio (Business Model Canvas)**

| Artefato pedido | Onde está |
|---|---|
| Canvas preenchido | [docs/fase4/canvas.pdf](docs/fase4/canvas.pdf) · [versão em texto](docs/fase4/canvas.md) · no app: página **Modelo de negócio** (`/canvas`) |
| Canvas da proposta de valor (extra) | [docs/fase4/proposta_valor.pdf](docs/fase4/proposta_valor.pdf) · [versão em texto](docs/fase4/proposta_valor.md) · no app: `/proposta-valor` |
| Vídeo (2 a 4 min) sobre o modelo de negócio e a proposta de valor | *[link do YouTube]* · roteiro: [docs/fase4/roteiro_video.md](docs/fase4/roteiro_video.md) |

Extra (não exigido pelo enunciado): plano de validação com entrevistas e fotos de campo em
[docs/fase4/validacao.md](docs/fase4/validacao.md).

**Grupo:** *[nome — RM]*

---

## Fase 1 — Diagnóstico de Plantas por Visão Computacional

Recebe fotos de plantas, identifica a espécie, classifica como **saudável** ou
**doente**, aponta o agente causal, recomenda o manejo e exporta tudo em CSV e
JSON.

O sistema tem **dois motores de diagnóstico** com forças opostas — e a
comparação entre eles é um resultado do trabalho, não um detalhe de
implementação.

| | CNN especializado | Visão generalista (VLM) |
|---|---|---|
| Modelo | MobileNetV2 treinado por nós | Google Gemini |
| Cobertura | 12 condições em 5 culturas | Qualquer planta |
| Confiança | Probabilidade real (softmax) | Autoavaliação em palavras |
| Acurácia | Mensurável por classe | Não mensurável por classe |
| Custo | Zero, roda offline | Chamada de API (camada gratuita) |
| Latência | ~100 ms por imagem | ~2 s por imagem |

**Modo automático:** o CNN responde primeiro; se nenhuma classe atingir a
confiança mínima, a imagem passa para o generalista. Isso dá diagnóstico
medido onde o modelo treinado é competente e cobertura aberta no resto.

---

## Requisitos

- Python 3.12
- ~800 MB livres (TensorFlow)
- Chave gratuita do Gemini (opcional — só para o motor generalista)

No Windows o comando `python` costuma cair na stub da Microsoft Store. Use o
launcher `py`:

```bash
py -3.12 -m venv .venv
```

Instale as dependências:

```bash
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Chave do Gemini

Pegue uma chave gratuita em <https://aistudio.google.com/apikey> — não pede
cartão. Depois copie o modelo e preencha:

```bash
copy .env.example .env
```

Abra o `.env` e substitua o placeholder pela sua chave:

```
GEMINI_API_KEY=AIza...
```

Pronto — app e linha de comando leem daí sozinhos, sem digitar nada de novo.

Ordem de precedência: variável de ambiente do sistema → `.env` → campo da barra
lateral do app. A barra lateral serve para uso pontual; a chave digitada ali
vale só naquela sessão do navegador.

Sem chave nenhuma, o motor CNN continua funcionando normalmente.

> **O `.env` está no `.gitignore` e não pode ir no `.zip` da entrega.** Antes de
> compactar, confira que ele não está lá — a chave é pessoal e fica exposta a
> quem receber o arquivo. O `.env.example`, que não tem valor real, pode e deve
> ser versionado.

---

## Como rodar

**Interface web:**

```bash
.venv\Scripts\python.exe servidor.py
```

Abra <http://localhost:8000>. Arraste uma foto para o centro da tela (ou clique,
ou cole com `Ctrl+V`) e o laudo aparece abaixo. Cada análise é salva no
histórico automaticamente, com a miniatura da foto — clique num cartão para
reabrir o laudo depois.

Para abrir do celular, na mesma rede Wi-Fi:

```bash
.venv\Scripts\python.exe servidor.py --publico
```

**Linha de comando (lote de uma pasta):**

```bash
.venv\Scripts\python.exe classificar_pasta.py dados/campo --motor comparacao
```

O `--motor` aceita `auto`, `cnn`, `vlm` e `comparacao`. O modo `comparacao`
roda os dois motores em cada imagem e grava as duas linhas no CSV — é o que
alimenta a tabela comparativa do relatório.

---

## Fase 2 — Painel analítico

O AgroSmart ganhou uma camada analítica: um pipeline **PySpark** (RAW → Bronze → Silver → Gold), que
roda localmente ou no **Databricks Free Edition**, e um **painel interativo** em
<http://localhost:8000/dashboard> (menu "Painel analítico"). Análises reais feitas na tela principal
aparecem no painel na hora (botão **Ver no painel**), lidas direto do SQLite; os dados simulados vêm
do pacote processado pelo pipeline. O painel não precisa de Spark nem de Java, e o diagnóstico da
Fase 1 continua igual.

```bash
.venv\Scripts\python.exe -m pip install -r requirements-spark.txt   # pipeline local (Java 17 em JAVA_HOME)
.venv\Scripts\python.exe ferramentas\gerar_dados_simulados.py       # dados de demonstração
.venv\Scripts\python.exe ferramentas\executar_pipeline.py           # RAW → Gold → pacote
.venv\Scripts\python.exe servidor.py                                 # abra /dashboard
.venv\Scripts\python.exe -m pytest                                   # testes (requirements-dev.txt)
```

Os dados **simulados** servem para demonstração e aparecem sempre identificados como tal. Detalhes
em [docs/fase2_arquitetura.md](docs/fase2_arquitetura.md),
[docs/fase2_dados_e_execucao.md](docs/fase2_dados_e_execucao.md) e
[docs/fase2_roteiro_video.md](docs/fase2_roteiro_video.md).

---

## Fase 3 — Inteligência no campo (automação)

Dados novos chegam a uma **pasta monitorada** (`dados/entrada/`). Um monitor em **micro-batch** lê só o que
ainda não foi processado (checkpoint por arquivo + chave única por registro), aplica **5 regras booleanas**
(R1 infestação > 30%, R2 mesmo problema 3 dias seguidos, R3 irrigação com histerese, R4 clima de requeima,
R5 pragas na armadilha) e dispara as **ações sozinho**: arquivo de alerta, relatório de intervenção / plano de
controle, e-mail (`.eml`, ou SMTP real se configurado no `.env`) e simulador de irrigação. Tudo aparece ao
vivo em <http://localhost:8000/automacao>. Só biblioteca padrão + SQLite: não precisa de Spark, Java nem Kafka.

```bash
.venv\Scripts\python.exe ferramentas\monitor_fase3.py --reiniciar        # terminal 1: fica rodando
.venv\Scripts\python.exe servidor.py                                       # terminal 2: abra /automacao
.venv\Scripts\python.exe ferramentas\gerar_dados_fase3.py --continuo      # terminal 3: dados chegando
.venv\Scripts\python.exe ferramentas\gerar_dados_fase3.py --reenviar 4    # prova: nada é reprocessado
.venv\Scripts\python.exe -m pytest testes\test_automacao.py
```

Documento da entrega (regras, fluxograma, tabela de decisão, dicionário de dados, justificativa do
micro-batch e evidências): [docs/fase3/AgroSmart_Fase3_Documento.pdf](docs/fase3/AgroSmart_Fase3_Documento.pdf)
(fonte em `docs/fase3/documento_fase3.html`). Roteiro do vídeo: [docs/fase3/roteiro_video.md](docs/fase3/roteiro_video.md).
Prints e logs da execução: `docs/fase3/evidencias/`.

---

## Treinar o modelo CNN

O treino roda no **Google Colab** com GPU gratuita — não precisa de nada
instalado na máquina.

1. Abra `notebooks/treino_agrosmart.ipynb` no Colab.
2. `Ambiente de execução` → `Alterar o tipo` → **GPU T4**.
3. `Executar tudo` (cerca de 20–30 minutos).
4. Baixe o `agrosmart_modelo.zip` gerado e distribua o conteúdo:
   - `agrosmart_mobilenetv2.keras` e `classes.json` → `modelo/`
   - `*.png` e `metricas.json` → `docs/`

### Desenvolver sem o modelo treinado

```bash
.venv\Scripts\python.exe ferramentas\gerar_stub.py
```

Gera um modelo de mesma arquitetura com o topo aleatório. Os diagnósticos do
CNN serão aleatórios — serve só para validar o fluxo.

---

## Classes do CNN especializado

| Cultura | Condições |
|---|---|
| Maçã | Saudável · Sarna-da-macieira |
| Milho | Saudável · Ferrugem comum |
| Uva | Saudável · Podridão-negra |
| Batata | Saudável · Pinta-preta |
| Tomate | Saudável · Requeima · Mancha de septória · **Ácaro-rajado** (praga) |

O rótulo binário exigido pela atividade (*saudável* / *doente*) é derivado da
classe prevista. Fora desta lista — roseiras, ornamentais, frutíferas não
treinadas — só o motor generalista consegue diagnosticar.

### Rejeição de imagens fora do domínio

Quando nenhuma classe atinge a confiança mínima (padrão **60%**), o CNN se
declara **indeterminado** em vez de emitir um laudo errado com aparência de
certeza. No modo automático é esse limiar que aciona o generalista. Ajustável
pela barra lateral.

---

## Formato da exportação

17 campos por laudo, entre eles `motor`, `especie`, `diagnostico`, `condicao`,
`sintomas_observados`, `manejo_recomendado` e `observacoes`.

- **CSV** — separador `;`, decimal `,` e encoding `utf-8-sig`. É o dialeto que o
  Excel em português abre com colunas separadas e acentos corretos.
- **JSON** — bloco `metadata` (contagens por motor e por condição, limiar, data)
  e lista `resultados`.

A coluna `confianca` carrega a probabilidade do CNN e **fica vazia nas linhas do
generalista**: converter uma autoavaliação de "média" em um número daria a ela
uma precisão que não tem. A confiança legível dos dois motores está em
`confianca_texto`.

---

## Estrutura

```
servidor.py               API FastAPI + serve o frontend
web/                      Interface (index.html, estilo.css, app.js)
classificar_pasta.py      Diagnóstico em lote por linha de comando
app.py                    Interface Streamlit antiga (mantida como reserva)
.env.example              Modelo de configuração (copie para .env)
src/
  config.py               Carrega o .env e resolve a chave do Gemini
  historico.py            Persistência dos laudos em SQLite
  tipos.py                Resultado compartilhado pelos dois motores
  rotulos.py              Catálogo das 12 classes do CNN
  arquitetura.py          Definição da rede
  inferencia.py           Motor CNN
  vlm.py                  Motor generalista (Gemini)
  diagnostico.py          Orquestração entre os dois motores
  exportacao.py           Geração do CSV e do JSON
ferramentas/gerar_stub.py Modelo de pesos aleatórios para desenvolvimento
notebooks/                Notebook de treino (Colab)
modelo/                   Modelo treinado + classes.json
dados/exemplos/           Amostras do PlantVillage
dados/campo/              Fotos reais de celular
docs/                     Gráficos e métricas gerados no treino + documentação da Fase 2
exportacoes/              Saída do CSV e do JSON

# Fase 2
src/analitica.py          Leitura do pacote processado para o painel (sem Spark)
src/pipeline/             Contrato, ingestão, normalização, transformações Spark, pacote
web/dashboard.*           Painel analítico (/dashboard)
ferramentas/              gerar_dados_simulados · exportar_snapshot · executar_pipeline · importar_processados
notebooks/pipeline_fase2_databricks.ipynb   Pipeline no Databricks (Delta)
dados/simulados/          Dados de demonstração (semente fixa)
dados/raw|bronze|silver|gold/   Camadas geradas (fora do Git)
dados/processados/        Pacotes publicados para o painel (ATUAL.json aponta o vigente)
testes/                   pytest: ingestão, pipeline Spark, API analítica

# Fase 3
src/automacao/            contrato, ingestão incremental, regras R1–R5, ações, monitor, painel
ferramentas/monitor_fase3.py      monitor da pasta dados/entrada/ (micro-batch)
ferramentas/gerar_dados_fase3.py  produtor de dados simulados (laudos + sensores)
web/automacao.*           página /automacao (alertas, ações, irrigação, checkpoint)
docs/fase3/               documento PDF, roteiro do vídeo, evidências (prints, logs, exemplos)
dados/entrada/ e dados/fase3/     pasta monitorada e estado/saídas (gerados, fora do Git)

# Fase 4
docker-compose.yml        kafka + api + consumidor (+ produtor no perfil demo)
Dockerfile                imagem agrosmart:fase4, usada pela api, pelo consumidor e pelo produtor
src/streaming/            tópicos Kafka e publicação
ferramentas/produtor_stream.py    produtor de demonstração (fotos de exemplo + cenário simulado)
ferramentas/consumidor_stream.py  consumidor: validação, deduplicação, regras R1–R5, alertas
src/revisao.py · web/revisao.*    fila de revisão do agrônomo (/revisao)
src/seguranca.py          login opcional, perfis, checagem de origem, limites de upload
docs/fase4/               arquitetura, canvas, proposta de valor, roteiro do vídeo, validação, evidências
```

`src/rotulos.py` define a ordem dos índices de saída da rede. O app compara essa
ordem com o `classes.json` do modelo ao carregar e recusa arquivos incompatíveis,
em vez de produzir diagnósticos trocados silenciosamente.

---

## Limitações conhecidas

**CNN.** O PlantVillage é composto por folhas destacadas sobre fundo uniforme de
laboratório. A acurácia medida no conjunto de teste **não** se transfere
integralmente para fotos de celular no campo, com sombra, solo ao fundo e foco
irregular. Por isso o projeto mantém `dados/exemplos/` (padrão PlantVillage) e
`dados/campo/` (fotos reais) separados — a comparação entre as duas acurácias
está no relatório técnico.

**Generalista.** Não tem acurácia mensurável por classe: a "confiança" é uma
autoavaliação do próprio modelo, não uma probabilidade calibrada. Pode errar a
espécie e pode descrever sintomas plausíveis que não estão na foto. O laudo é
uma **triagem**, não um parecer técnico — decisões de aplicação de defensivo
exigem engenheiro agrônomo.
