# Fase 4 — Pipeline em streaming e contêineres

Projeto acadêmico FIAP, sem relação com a empresa Agrosmart.

## 1. Pipeline de dados

```mermaid
flowchart LR
  subgraph Entradas
    TELA[Foto enviada na tela]
    PI[Produtor: fotos de exemplo<br/>classificadas pelo CNN]
    PC[Produtor: cenário de 7 dias<br/>laudos e sensores simulados]
  end
  TELA --> API[API FastAPI<br/>diagnóstico]
  API -->|publica o laudo| T1
  PI --> T1([agrosmart.imagens.classificadas])
  PC --> T1
  PC --> T2([agrosmart.sensores.leituras])
  AGR[Agrônomo em /revisao] --> API
  API -->|publica a decisão| T3([agrosmart.laudos.revisados])
  T1 --> CON[Consumidor<br/>validação, deduplicação, regras R1 a R5]
  T2 --> CON
  T3 --> CON
  CON --> DB[(SQLite no volume)]
  CON --> ACOES[Alerta, relatório, e-mail,<br/>irrigação simulada]
  CON --> T4([agrosmart.alertas])
  DB --> PAINEL[/automacao/]
```

| Tópico | Quem publica | Quem consome | Conteúdo |
|---|---|---|---|
| `agrosmart.imagens.classificadas` | API e produtor | consumidor | Laudo no contrato da Fase 2 (sem a imagem) |
| `agrosmart.sensores.leituras` | produtor | consumidor | Leitura de sensor (**simulada**) |
| `agrosmart.laudos.revisados` | API | consumidor | Confirmação, correção ou pedido de nova foto |
| `agrosmart.alertas` | consumidor | ninguém ainda (ponto de integração) | Alertas disparados |

### Garantias

- **Sem processamento em dobro:** o offset só é confirmado depois do lote gravado e avaliado. Mensagem relida é descartada pela chave única do registro.
- **Ordem:** um tópico, uma partição. A chave é `propriedade|talhão`.
- **Dado ruim:** mensagem inválida vai para a tabela de rejeitados, com o motivo.
- **Broker fora do ar:** o diagnóstico na tela continua funcionando; o laudo fica no histórico, mas **não é republicado depois**.

### Limites do protótipo

- Um broker, sem replicação, sem autenticação nem TLS (só acessível dentro da rede do compose).
- Correção do agrônomo reavalia o talhão, mas não retira alertas já emitidos.
- As regras usam janelas por talhão; foto enviada sem propriedade e talhão não dispara alerta.
- Sensores e irrigação são simulados.

A Fase 3 (pasta monitorada) continua funcionando sem Kafka.

## 2. Contêineres

| Serviço | Imagem | Papel |
|---|---|---|
| `kafka` | `apache/kafka:3.9.1` | Broker em modo KRaft |
| `api` | `agrosmart:fase4` (`Dockerfile`) | Diagnóstico, painéis e revisão em `127.0.0.1:8000` |
| `consumidor` | mesma imagem | Regras e ações |
| `produtor` | mesma imagem, perfil `demo` | Simula a entrada contínua |

`api` e `consumidor` compartilham o volume `estado` (histórico e estado das regras), que sobrevive a `docker compose down`.

## 3. Como rodar

```bash
docker compose up -d --build
docker compose --profile demo run --rm produtor
docker compose logs -f consumidor
docker compose --profile demo run --rm produtor python ferramentas/produtor_stream.py --reenviar 4
docker compose down        # com -v apaga também o volume
```

Painéis: <http://localhost:8000>, `/automacao`, `/revisao` e `/dashboard`.

## 4. Segurança

| Controle | Onde |
|---|---|
| Login e perfis `produtor` / `agronomo` (se houver senha definida) | `src/seguranca.py` |
| Recusa de requisição de outra origem | `src/seguranca.py` |
| Upload limitado a 10 MB e 40 megapixels | `servidor.py` |
| Erro interno não devolve detalhe ao cliente | `servidor.py` |
| Foto só vai ao Gemini com autorização marcada na tela | `web/index.html`, `servidor.py` |
| API só em `127.0.0.1`; broker sem porta publicada | `docker-compose.yml` |
| Contêiner sem root | `Dockerfile` |

**Falta para produção:** HTTPS, senhas por pessoa, trilha de auditoria persistente, backup, retenção e termo de privacidade (LGPD). A autorização do Gemini vale para a tela; a linha de comando não pede.
