"""Controles básicos de segurança da API (Fase 4).

* **Login (HTTP Basic)** — ligado quando `AGROSMART_SENHA` ou
  `AGROSMART_SENHA_AGRONOMO` está definida. Sem nenhuma das duas o app segue
  aberto, para uso local. Usuários fixos: `produtor` e `agronomo`.
* **Perfil** — apagar (`DELETE`) e revisar laudos (`POST /api/revisao/...`)
  exigem `agronomo`.
* **Origem** — requisição que altera estado vinda de outro site é recusada
  (o navegador reenvia a senha do Basic sozinho, então isso evita CSRF).
* **Limites** de tamanho de upload e cabeçalhos defensivos.

Limitação: HTTP Basic só protege o transporte se houver HTTPS na frente.
"""

from __future__ import annotations

import base64
import binascii
import logging
import os
import secrets
from urllib.parse import urlsplit

from fastapi import Request
from fastapi.responses import JSONResponse

LIMITE_BYTES = 10 * 1024 * 1024
LIMITE_PIXELS = 40_000_000
PRODUTOR, AGRONOMO = "produtor", "agronomo"
_METODOS_SEGUROS = ("GET", "HEAD", "OPTIONS")

log = logging.getLogger("agrosmart.seguranca")


def _senhas() -> dict[str, str]:
    senhas = {PRODUTOR: os.environ.get("AGROSMART_SENHA") or "",
              AGRONOMO: os.environ.get("AGROSMART_SENHA_AGRONOMO") or ""}
    return {usuario: senha for usuario, senha in senhas.items() if senha}


def ativa() -> bool:
    return bool(_senhas())


def usuario_autenticado(cabecalho: str | None) -> str | None:
    if not cabecalho or not cabecalho.lower().startswith("basic "):
        return None
    try:
        usuario, _, senha = base64.b64decode(cabecalho[6:], validate=True).decode("utf-8").partition(":")
    except (binascii.Error, UnicodeDecodeError, ValueError):
        return None
    esperada = _senhas().get(usuario)
    if esperada and secrets.compare_digest(senha.encode(), esperada.encode()):
        return usuario
    return None


def exige_agronomo(metodo: str, caminho: str) -> bool:
    return metodo == "DELETE" or (metodo not in _METODOS_SEGUROS and caminho.startswith("/api/revisao"))


def _recusar(status: int, detalhe: str, cabecalhos: dict | None = None) -> JSONResponse:
    return JSONResponse({"detail": detalhe}, status_code=status, headers=cabecalhos)


async def proteger(requisicao: Request, proximo):
    metodo, caminho = requisicao.method, requisicao.url.path

    if metodo not in _METODOS_SEGUROS:
        origem = requisicao.headers.get("origin")
        if origem and urlsplit(origem).netloc != requisicao.headers.get("host"):
            return _recusar(403, "Requisição de outra origem recusada.")

    if ativa():
        usuario = usuario_autenticado(requisicao.headers.get("authorization"))
        if usuario is None:
            return _recusar(401, "Login necessário.", {"WWW-Authenticate": 'Basic realm="AgroSmart"'})
        if exige_agronomo(metodo, caminho) and usuario != AGRONOMO:
            return _recusar(403, "Ação restrita ao perfil agrônomo.")
        if metodo not in _METODOS_SEGUROS:
            log.info("auditoria: %s %s por %s", metodo, caminho, usuario)

    resposta = await proximo(requisicao)
    resposta.headers["X-Content-Type-Options"] = "nosniff"
    resposta.headers["X-Frame-Options"] = "DENY"
    resposta.headers["Referrer-Policy"] = "no-referrer"
    return resposta
