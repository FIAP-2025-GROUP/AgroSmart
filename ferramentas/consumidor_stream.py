"""Consumidor da Fase 4: lê os tópicos Kafka, aplica as regras R1–R5 e publica os alertas.

    set AGROSMART_KAFKA=localhost:9092
    .venv\\Scripts\\python.exe ferramentas\\consumidor_stream.py

O offset só é confirmado **depois** que o lote foi gravado e avaliado. Se o
processo cair no meio, as mensagens são relidas e a chave única de cada
registro impede o processamento em dobro.
"""

from __future__ import annotations

import json
import logging
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src import streaming  # noqa: E402
from src.automacao.contratos import Ambiente  # noqa: E402
from src.automacao.motor import Monitor, configurar_log  # noqa: E402
from src.streaming import publicacao  # noqa: E402

INTERVALO_S = 3.0
GRUPO = "agrosmart-automacao"
log = logging.getLogger("agrosmart.fase3")  # mesmo log do monitor


def criar_topicos(servidores: str) -> None:
    from kafka.admin import KafkaAdminClient, NewTopic
    from kafka.errors import TopicAlreadyExistsError

    admin = KafkaAdminClient(bootstrap_servers=servidores)
    try:
        existentes = set(admin.list_topics())
        novos = [NewTopic(nome, num_partitions=1, replication_factor=1)
                 for nome in streaming.TOPICOS if nome not in existentes]
        if novos:
            admin.create_topics(novos)
    except TopicAlreadyExistsError:
        pass
    finally:
        admin.close()


def separar(registros_por_particao: dict) -> tuple[list, list, list]:
    """Resposta do `poll` → (laudos, sensores, revisões)."""
    laudos, sensores, revisoes = [], [], []
    for particao, mensagens in registros_por_particao.items():
        for m in mensagens:
            texto = m.value.decode("utf-8", errors="replace")
            if particao.topic == streaming.TOPICO_LAUDOS:
                laudos.append((m.offset, texto))
            elif particao.topic == streaming.TOPICO_SENSORES:
                sensores.append((m.offset, texto))
            else:
                try:
                    revisao = json.loads(texto)
                except json.JSONDecodeError:
                    revisao = None
                if isinstance(revisao, dict):
                    revisoes.append(revisao)
    return laudos, sensores, revisoes


def main() -> None:
    from kafka import KafkaConsumer

    servidores = streaming.servidores()
    if not servidores:
        raise SystemExit("Defina AGROSMART_KAFKA (ex.: localhost:9092 ou kafka:9092).")

    ambiente = Ambiente.padrao()
    configurar_log(ambiente)
    criar_topicos(servidores)
    consumidor = KafkaConsumer(
        streaming.TOPICO_LAUDOS, streaming.TOPICO_SENSORES, streaming.TOPICO_REVISOES,
        bootstrap_servers=servidores, group_id=GRUPO,
        enable_auto_commit=False, auto_offset_reset="earliest",
    )
    monitor = Monitor(ambiente)
    monitor.intervalo = INTERVALO_S
    nomes = {"laudo": streaming.TOPICO_LAUDOS, "sensor": streaming.TOPICO_SENSORES}
    log.info("Consumidor da Fase 4 ligado a %s. Ctrl+C para parar.", servidores)
    try:
        while True:
            inicio = time.monotonic()
            laudos, sensores, revisoes = separar(consumidor.poll(timeout_ms=int(INTERVALO_S * 1000)))
            # Erro aqui encerra o processo sem confirmar o offset; ao religar, o lote é relido.
            resumo = monitor.ciclo_stream(laudos, sensores, revisoes, topicos=nomes)
            if laudos or sensores or revisoes:
                consumidor.commit()
            publicacao.publicar(streaming.TOPICO_ALERTAS, resumo.alertas)
            # Junta as mensagens que chegam próximas num só micro-batch.
            time.sleep(max(0.0, 1.0 - (time.monotonic() - inicio)))
    except KeyboardInterrupt:
        log.info("Consumidor encerrado pelo usuário.")
    finally:
        consumidor.close()
        monitor.fechar()


if __name__ == "__main__":
    main()
