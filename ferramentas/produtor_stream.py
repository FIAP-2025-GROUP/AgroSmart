"""Produtor da Fase 4: simula a entrada contínua de dados nos tópicos Kafka.

    .venv\\Scripts\\python.exe ferramentas\\produtor_stream.py                    # cenário de 7 dias
    .venv\\Scripts\\python.exe ferramentas\\produtor_stream.py --imagens          # + fotos classificadas pelo CNN
    .venv\\Scripts\\python.exe ferramentas\\produtor_stream.py --reenviar 4       # prova de que nada duplica

* Sensores e laudos do cenário vêm do gerador da Fase 3 (**simulados**).
* `--imagens` classifica de verdade, com o CNN, as fotos de `dados/exemplos/` e
  publica o resultado marcado como `simulado` / `imagem_referencia`: são imagens
  do PlantVillage, não de uma lavoura.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "ferramentas"))

import gerar_dados_fase3 as gerador  # noqa: E402
from src import streaming  # noqa: E402
from src.pipeline import contratos as c  # noqa: E402
from src.streaming import publicacao  # noqa: E402

PROPRIEDADE_DEMO = "Demonstração com imagens de referência"


def laudos_do_dia(n_dia: int) -> list[dict]:
    saida = []
    for linha in gerador.laudos_do_dia(n_dia):
        try:
            saida.append(json.loads(linha))
        except json.JSONDecodeError:  # o cenário inclui uma linha truncada de propósito
            continue
    return saida


def laudos_de_imagens(pasta: Path) -> list[dict]:
    """Classifica as fotos com o CNN e devolve um laudo por foto, no contrato do pipeline."""
    from PIL import Image

    from src import inferencia

    caminhos = sorted(pasta.glob("*.jpg"))
    resultados = inferencia.predizer_lote([(p.name, Image.open(p)) for p in caminhos])
    saida = []
    for r in resultados:
        registro = c.registro_vazio()
        registro.update(
            versao_schema=c.VERSAO_SCHEMA, origem_instancia="produtor-imagens",
            id_laudo=f"img:{r.arquivo}", id_analise=f"img:{r.arquivo}", arquivo=r.arquivo,
            data_analise=r.data_hora, origem_dado=c.ORIGEM_SIMULADO, tipo_amostra="imagem_referencia",
            propriedade=PROPRIEDADE_DEMO, talhao="D1", especie_original=r.especie, condicao=r.condicao,
            diagnostico_original=r.diagnostico, agente_original=r.agente, motor=r.motor,
            modelo_versao=r.modelo_versao, confianca=r.confianca, confianca_texto=r.confianca_texto,
            sintomas=r.sintomas, manejo=r.manejo,
        )
        saida.append(registro)
    return saida


def _enviar(topico: str, registros: list[dict]) -> None:
    entregues = publicacao.publicar(topico, registros)
    if entregues != len(registros):
        raise SystemExit(f"Falha ao publicar em {topico}. O broker está no ar?")
    print(f"{datetime.now():%H:%M:%S}  {topico:<34} {entregues:>3} mensagem(ns)", flush=True)


def main() -> None:
    p = argparse.ArgumentParser(description="Produtor de dados em streaming (Fase 4).")
    p.add_argument("--intervalo", type=float, default=3.0, help="segundos entre envios")
    p.add_argument("--imagens", action="store_true", help="classifica dados/exemplos com o CNN e publica")
    p.add_argument("--reenviar", type=int, metavar="DIA", help="publica de novo um dia (1 a 7)")
    a = p.parse_args()

    if not streaming.servidores():
        raise SystemExit("Defina AGROSMART_KAFKA (ex.: localhost:9092 ou kafka:9092).")

    if a.reenviar:
        if not 1 <= a.reenviar <= gerador.DIAS:
            raise SystemExit(f"--reenviar aceita de 1 a {gerador.DIAS}.")
        _enviar(streaming.TOPICO_LAUDOS, laudos_do_dia(a.reenviar))
        _enviar(streaming.TOPICO_SENSORES, gerador.leituras_do_dia(a.reenviar))
        return

    if a.imagens:
        for laudo in laudos_de_imagens(RAIZ / "dados" / "exemplos"):
            _enviar(streaming.TOPICO_LAUDOS, [laudo])
            print(f"          {laudo['arquivo']}: {laudo['diagnostico_original']} ({laudo['confianca_texto']})",
                  flush=True)
            time.sleep(min(a.intervalo, 1.0))

    for n_dia in range(1, gerador.DIAS + 1):
        print(f"--- dia {n_dia} do cenário simulado", flush=True)
        _enviar(streaming.TOPICO_LAUDOS, laudos_do_dia(n_dia))
        time.sleep(a.intervalo)
        for hora in gerador.HORAS:
            _enviar(streaming.TOPICO_SENSORES, gerador.leituras_do_dia(n_dia, hora))
            time.sleep(a.intervalo)
    print("Cenário completo publicado.", flush=True)


if __name__ == "__main__":
    main()
