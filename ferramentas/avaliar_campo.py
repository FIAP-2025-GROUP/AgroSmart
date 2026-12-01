"""Mede o CNN em fotos de campo (Fase 4).

    .venv\\Scripts\\python.exe ferramentas\\avaliar_campo.py

Precisa de `dados/campo/` com as fotos e um `gabarito.csv` (separador `;`):

    arquivo;classe
    foto_01.jpg;tomato_late_blight
    foto_02.jpg;fora_do_catalogo

`classe` é um id de `src/rotulos.py` ou `fora_do_catalogo` (o certo é recusar).
Grava `docs/fase4/campo_metricas.json`. Sem fotos, não há número a apresentar.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src import rotulos  # noqa: E402

FORA = "fora_do_catalogo"
PASTA = RAIZ / "dados" / "campo"
SAIDA = RAIZ / "docs" / "fase4" / "campo_metricas.json"


def metricas(casos: list[tuple[str, str, float]], limiar: float) -> dict:
    """`casos`: (classe verdadeira, classe prevista, confiança)."""
    no_catalogo = [x for x in casos if x[0] != FORA]
    fora = [x for x in casos if x[0] == FORA]
    aceitos = [x for x in no_catalogo if x[2] >= limiar]

    def razao(n: int, d: int) -> dict:
        return {"acertos": n, "total": d, "taxa": round(n / d, 4) if d else None}

    return {
        "limiar": limiar,
        "fotos": len(casos),
        "acuracia_sem_recusa": razao(sum(v == p for v, p, _ in no_catalogo), len(no_catalogo)),
        "aceitos_pelo_limiar": razao(len(aceitos), len(no_catalogo)),
        "acuracia_nos_aceitos": razao(sum(v == p for v, p, _ in aceitos), len(aceitos)),
        "fora_do_catalogo_recusados": razao(sum(c < limiar for _, _, c in fora), len(fora)),
    }


def ler_gabarito(caminho: Path) -> list[tuple[str, str]]:
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        linhas = [(x["arquivo"].strip(), x["classe"].strip()) for x in csv.DictReader(arquivo, delimiter=";")]
    validas = set(rotulos.IDS_ORDENADOS) | {FORA}
    erradas = sorted({classe for _, classe in linhas} - validas)
    if erradas:
        raise SystemExit(f"Classes desconhecidas no gabarito: {', '.join(erradas)}")
    return linhas


def main() -> None:
    gabarito = PASTA / "gabarito.csv"
    if not gabarito.is_file():
        raise SystemExit(f"Falta {gabarito}. Veja o formato no início deste arquivo e em docs/fase4/validacao.md.")

    from PIL import Image

    from src import inferencia

    linhas = ler_gabarito(gabarito)
    resultados = inferencia.predizer_lote([(nome, Image.open(PASTA / nome)) for nome, _ in linhas], limiar=0.0)
    casos = [(classe, r.ranking[0].id_classe, r.ranking[0].confianca)
             for (_, classe), r in zip(linhas, resultados)]
    saida = metricas(casos, rotulos.LIMIAR_CONFIANCA)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(saida, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(saida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
