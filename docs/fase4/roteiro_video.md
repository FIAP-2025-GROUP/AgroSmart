# Fase 4 — Roteiro do vídeo (cerca de 3 min; o enunciado pede 2 a 4)

Digam sempre o que é simulado. Não citem clientes, preços ou mercado que não foram verificados.

## Preparação

```bash
docker compose down -v
docker compose up -d --build
```

Abram `http://localhost:8000`, `/automacao`, `/revisao`, o `canvas.pdf` e um terminal com `docker compose logs -f consumidor`.

| Tempo | Tela | Fala |
|---|---|---|
| 0:00–0:25 | Canvas, proposta de valor | "Entre ver uma mancha na folha e ter uma opinião técnica passam dias. Nossa proposta: a foto vira triagem e, na dúvida, um agrônomo confirma." |
| 0:25–0:55 | Canvas, segmentos e receita | "Quem paga é o agrônomo ou a assistência técnica; quem usa é o pequeno produtor de tomate e batata. Cobramos por laudo revisado. É hipótese: o preço sai das entrevistas." |
| 0:55–1:10 | Canvas, o que não somos | "Não vendemos clima, hardware nem dados." |
| 1:10–1:45 | Terminal: `docker compose ps` e `docker compose --profile demo run --rm produtor` | "Quatro contêineres. O produtor simula a entrada contínua: fotos de exemplo classificadas pelo CNN, laudos e sensores simulados, passando por tópicos Kafka." |
| 1:45–2:10 | `/automacao` e log | "O consumidor valida, aplica cinco regras e dispara alerta, relatório e e-mail simulado." |
| 2:10–2:35 | `/` e depois `/revisao` | Enviar uma foto com propriedade e talhão preenchidos; confirmar ou corrigir. "A decisão volta pelo Kafka e o talhão é reavaliado." |
| 2:35–2:50 | `produtor_stream.py --reenviar 4` | "Reenviamos um dia inteiro: nada é processado em dobro." |
| 2:50–3:15 | `validacao.md` | "O que já sabemos e o que falta: precisão em campo e entrevistas." |

Atualizem a última fala com o que for realmente feito até a gravação.
