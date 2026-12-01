"""Checagem simples da foto antes do diagnóstico: pede outra quando a imagem é ruim.

São heurísticas com limites escolhidos à mão, não calibradas em campo. Elas só
geram aviso; não bloqueiam a análise nem mudam o resultado do modelo.
"""

from __future__ import annotations

import numpy as np
from PIL import Image

LADO_MINIMO = 224          # entrada do modelo: menor que isso é ampliado
BRILHO_MINIMO = 45.0       # média de 0 a 255
BRILHO_MAXIMO = 225.0
NITIDEZ_MINIMA = 40.0      # variância do laplaciano numa cópia de 512 px


def nitidez(cinza: np.ndarray) -> float:
    laplaciano = (cinza[:-2, 1:-1] + cinza[2:, 1:-1] + cinza[1:-1, :-2] + cinza[1:-1, 2:]
                  - 4 * cinza[1:-1, 1:-1])
    return float(laplaciano.var())


def avaliar(imagem: Image.Image) -> list[str]:
    """Avisos para o usuário; lista vazia quando nada chama atenção."""
    avisos = []
    if min(imagem.size) < LADO_MINIMO:
        avisos.append("Foto muito pequena: tire outra mais de perto e em resolução maior.")
    copia = imagem.convert("L")
    copia.thumbnail((512, 512))
    cinza = np.asarray(copia, dtype="float32")
    brilho = float(cinza.mean())
    if brilho < BRILHO_MINIMO:
        avisos.append("Foto escura: tire outra com mais luz.")
    elif brilho > BRILHO_MAXIMO:
        avisos.append("Foto estourada de luz: evite sol direto e tire outra.")
    elif min(cinza.shape) >= 3 and nitidez(cinza) < NITIDEZ_MINIMA:
        avisos.append("Foto possivelmente fora de foco: confira o resultado ou tire outra.")
    return avisos
