"""Revisão de laudos por agrônomo (Fase 4).

Entram na fila os laudos **doentes** ou **indeterminados** ainda sem revisão. O
agrônomo confirma, corrige ou pede outra foto. O laudo original não é alterado:
a decisão fica na tabela `revisoes`, ao lado — é dela que sairão os exemplos de
campo rotulados para um próximo treino.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from . import historico, rotulos

CONFIRMADO, CORRIGIDO, NOVA_FOTO = "confirmado", "corrigido", "nova_foto"
DECISOES = (CONFIRMADO, CORRIGIDO, NOVA_FOTO)
CONDICOES_CORRECAO = (rotulos.CONDICAO_SAUDAVEL, rotulos.CONDICAO_DOENTE)
NA_FILA = (rotulos.CONDICAO_DOENTE, rotulos.CONDICAO_INDETERMINADA)


def _curto(texto: str | None, limite: int) -> str | None:
    texto = " ".join((texto or "").split())
    if len(texto) > limite:
        raise ValueError(f"Texto acima de {limite} caracteres.")
    return texto or None


def fila(limite: int = 50) -> list[dict[str, Any]]:
    """Laudos pendentes, os indeterminados primeiro e depois os mais recentes."""
    with historico._conectar() as conexao:
        linhas = conexao.execute(
            """SELECT l.id, l.arquivo, l.data_hora, l.motor, l.especie, l.diagnostico, l.condicao,
                      l.confianca_texto, l.sintomas, a.propriedade, a.talhao
               FROM laudos l
               LEFT JOIN analise_laudos v ON v.id_laudo = l.id
               LEFT JOIN analises a ON a.id_analise = v.id_analise
               WHERE l.condicao IN (?, ?) AND l.id NOT IN (SELECT id_laudo FROM revisoes)
               ORDER BY (l.condicao = ?) DESC, l.id DESC LIMIT ?""",
            (*NA_FILA, rotulos.CONDICAO_INDETERMINADA, limite)).fetchall()
    return [dict(linha) for linha in linhas]


def registrar(id_laudo: int, decisao: str, revisor: str, condicao: str | None = None,
              diagnostico: str | None = None, comentario: str | None = None) -> dict[str, Any]:
    """Grava a decisão. `KeyError` se o laudo não existe; `ValueError` se a entrada é inválida."""
    if decisao not in DECISOES:
        raise ValueError(f"Decisão inválida. Use: {', '.join(DECISOES)}.")
    revisor = _curto(revisor, 80)
    if not revisor:
        raise ValueError("Informe o nome de quem revisou.")
    diagnostico, comentario = _curto(diagnostico, 120), _curto(comentario, 500)
    if decisao == CORRIGIDO:
        if condicao not in CONDICOES_CORRECAO:
            raise ValueError("Ao corrigir, informe a condição: saudável ou doente.")
        if condicao == rotulos.CONDICAO_SAUDAVEL:
            diagnostico = "Saudável"
        if not diagnostico:
            raise ValueError("Ao corrigir, informe o diagnóstico.")
    else:
        condicao, diagnostico = None, None

    registro = {"id_laudo": id_laudo, "decisao": decisao, "condicao": condicao, "diagnostico": diagnostico,
                "comentario": comentario, "revisor": revisor,
                "data_hora": datetime.now().isoformat(timespec="seconds")}
    with historico._conectar() as conexao:
        if conexao.execute("SELECT 1 FROM laudos WHERE id = ?", (id_laudo,)).fetchone() is None:
            raise KeyError(id_laudo)
        conexao.execute(
            "INSERT OR REPLACE INTO revisoes (id_laudo, decisao, condicao, diagnostico, comentario, revisor, "
            "data_hora) VALUES (:id_laudo, :decisao, :condicao, :diagnostico, :comentario, :revisor, :data_hora)",
            registro)
    return registro
