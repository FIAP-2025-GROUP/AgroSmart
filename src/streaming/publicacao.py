"""Publicação nos tópicos Kafka. Falha de broker é registrada e nunca derruba o app."""

from __future__ import annotations

import json
import logging
from functools import lru_cache

from .. import historico
from ..pipeline import contratos as c
from ..pipeline import ingestao
from . import TOPICO_LAUDOS, TOPICO_REVISOES, servidores

log = logging.getLogger("agrosmart.streaming")


def ativa() -> bool:
    return servidores() is not None


@lru_cache(maxsize=1)
def produtor():
    """Produtor Kafka compartilhado. Import tardio: só quem usa streaming precisa do pacote."""
    from kafka import KafkaProducer

    return KafkaProducer(
        bootstrap_servers=servidores(),
        value_serializer=lambda v: json.dumps(v, ensure_ascii=False, default=str).encode("utf-8"),
        key_serializer=lambda k: k.encode("utf-8"),
        acks="all", max_block_ms=3000,
    )


def chave(registro: dict) -> str:
    """Mesma chave = mesma partição = ordem preservada dentro do talhão."""
    return f"{registro.get('propriedade')}|{registro.get('talhao')}"


def publicar(topico: str, registros: list[dict]) -> int:
    """Envia e espera a confirmação. Devolve quantos foram entregues (0 em caso de falha)."""
    if not registros:
        return 0
    try:
        envio = produtor()
        for futuro in [envio.send(topico, value=r, key=chave(r)) for r in registros]:
            futuro.get(timeout=10)
    except Exception as erro:
        log.warning("não foi possível publicar em %s: %s: %s", topico, type(erro).__name__, erro)
        return 0
    return len(registros)


def laudos_do_historico(ids: list[int]) -> list[dict]:
    """Laudos recém-gravados, no mesmo contrato do pipeline da Fase 2."""
    procurados = {f"{ingestao.INSTANCIA_PADRAO}:laudo:{i}" for i in ids}
    return [r for r in ingestao.ler_historico_sqlite(historico.CAMINHO_BANCO) if r["id_laudo"] in procurados]


def publicar_laudos(ids: list[int]) -> int:
    try:
        registros = laudos_do_historico(ids)
    except Exception as erro:
        log.warning("não foi possível ler os laudos para publicar: %s", erro)
        return 0
    return publicar(TOPICO_LAUDOS, registros)


def mensagem_de_revisao(revisao: dict) -> dict:
    """Identifica o laudo do mesmo jeito que ele foi publicado."""
    return {**revisao,
            "id_laudo": f"{ingestao.INSTANCIA_PADRAO}:laudo:{revisao['id_laudo']}",
            "origem_dado": c.ORIGEM_REAL, "origem_instancia": ingestao.INSTANCIA_PADRAO}


def publicar_revisao(revisao: dict) -> int:
    return publicar(TOPICO_REVISOES, [mensagem_de_revisao(revisao)])
