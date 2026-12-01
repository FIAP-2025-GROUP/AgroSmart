# Evidências da Fase 4

Geradas em 30/11/2026 com `docker compose` nesta máquina (porta 8090, porque a 8000 estava ocupada).
Dados **simulados** e fotos de referência de `dados/exemplos/`; a revisão foi feita por um teste, não por agrônomo.

| Arquivo | O que mostra |
|---|---|
| `docker_compose_ps.txt` | Serviços em execução |
| `offsets_topicos.txt` | Quantidade de mensagens em cada tópico |
| `consumidor.log` | Micro-batches, alertas, ações, reenvio ignorado, revisão e reinício |
| `01_diagnostico_em_conteiner.png` | Tela principal servida pelo contêiner |
| `02_automacao_kafka.png` | Painel de automação alimentado pelo Kafka |
| `03_revisao_agronomo.png` | Fila de revisão |

O enunciado pede print ou vídeo: tirem também um print do próprio terminal com `docker compose ps`.
