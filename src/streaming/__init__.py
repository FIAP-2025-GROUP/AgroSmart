"""Streaming da Fase 4: tópicos Kafka, publicação e consumo.

Fluxo: imagens classificadas e leituras de sensores entram em tópicos; o
consumidor aplica as regras da Fase 3 e publica os alertas; a revisão do
agrônomo volta pelo próprio Kafka e reavalia o talhão.
"""

from __future__ import annotations

import os

TOPICO_LAUDOS = "agrosmart.imagens.classificadas"
TOPICO_SENSORES = "agrosmart.sensores.leituras"
TOPICO_REVISOES = "agrosmart.laudos.revisados"
TOPICO_ALERTAS = "agrosmart.alertas"
TOPICOS = (TOPICO_LAUDOS, TOPICO_SENSORES, TOPICO_REVISOES, TOPICO_ALERTAS)


def servidores() -> str | None:
    """Endereço do broker (`AGROSMART_KAFKA`). None = streaming desligado."""
    return (os.environ.get("AGROSMART_KAFKA") or "").strip() or None
