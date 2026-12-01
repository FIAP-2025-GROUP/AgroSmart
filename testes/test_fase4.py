"""Testes da Fase 4: streaming sem broker, revisão, segurança e qualidade da foto."""

from __future__ import annotations

import base64
import json

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

import avaliar_campo
import produtor_stream
from src import historico, qualidade_foto, revisao, seguranca, streaming
from src.automacao.contratos import Ambiente
from src.automacao.motor import Monitor
from src.streaming import publicacao
from test_analises_reais import _contar, _enviar, _png, cliente, dublê  # noqa: F401 — fixtures


@pytest.fixture(autouse=True)
def sem_login_nem_broker(monkeypatch):
    for variavel in ("AGROSMART_SENHA", "AGROSMART_SENHA_AGRONOMO", "AGROSMART_KAFKA"):
        monkeypatch.delenv(variavel, raising=False)


@pytest.fixture
def monitor(tmp_path):
    m = Monitor(Ambiente(entrada=tmp_path / "entrada", base=tmp_path / "fase4"))
    yield m
    m.fechar()


def _mensagens(registros):
    return [(i, json.dumps(r, ensure_ascii=False)) for i, r in enumerate(registros)]


def _cenario(monitor):
    gerador = produtor_stream.gerador
    for dia in range(1, gerador.DIAS + 1):
        monitor.ciclo_stream(laudos=_mensagens(produtor_stream.laudos_do_dia(dia)))
        for hora in gerador.HORAS:
            monitor.ciclo_stream(sensores=_mensagens(gerador.leituras_do_dia(dia, hora)))


def _total(monitor, tabela, onde="1=1"):
    return monitor.conexao.execute(f"SELECT COUNT(*) FROM {tabela} WHERE {onde}").fetchone()[0]


# --------------------------------------------------------------------------- streaming
def test_cenario_por_mensagens_dispara_as_mesmas_regras(monitor):
    _cenario(monitor)
    por_regra = dict(monitor.conexao.execute("SELECT regra, COUNT(*) FROM alertas GROUP BY regra").fetchall())
    assert por_regra == {"R1": 1, "R2": 2, "R3": 4, "R4": 2, "R5": 3}
    assert _total(monitor, "rejeitados") == 1  # sensor marcando 140%


def test_mensagem_reentregue_nao_duplica_nem_age_de_novo(monitor):
    _cenario(monitor)
    antes = _total(monitor, "alertas"), _total(monitor, "acoes")
    resumo = monitor.ciclo_stream(laudos=_mensagens(produtor_stream.laudos_do_dia(4)),
                                  sensores=_mensagens(produtor_stream.gerador.leituras_do_dia(4)))
    assert resumo.novos == 0 and resumo.duplicados > 0 and not resumo.alertas
    assert (_total(monitor, "alertas"), _total(monitor, "acoes")) == antes


def test_mensagem_invalida_e_rejeitada_com_motivo(monitor):
    resumo = monitor.ciclo_stream(laudos=[(0, "{quebrado")])
    assert resumo.rejeitados == 1
    assert monitor.conexao.execute("SELECT motivos FROM rejeitados").fetchone()[0] == "json_invalido"


def test_revisao_do_agronomo_atualiza_o_laudo(monitor):
    laudo = produtor_stream.laudos_do_dia(1)[0]
    monitor.ciclo_stream(laudos=_mensagens([laudo]))
    base = {"id_laudo": laudo["id_laudo"], "origem_dado": laudo["origem_dado"],
            "origem_instancia": laudo["origem_instancia"]}
    monitor.ciclo_stream(revisoes=[{**base, "decisao": "corrigido", "condicao": "doente",
                                    "diagnostico": "Requeima"}])
    linha = monitor.conexao.execute("SELECT condicao, diagnostico FROM laudos").fetchone()
    assert tuple(linha) == ("doente", "Requeima")
    monitor.ciclo_stream(revisoes=[{**base, "decisao": "nova_foto"}])
    assert monitor.conexao.execute("SELECT condicao FROM laudos").fetchone()[0] == "indeterminado"


def test_laudo_enviado_pela_tela_e_publicado_no_contrato(cliente, dublê, monitor, monkeypatch):
    enviados = []
    monkeypatch.setenv("AGROSMART_KAFKA", "broker-de-teste:9092")
    monkeypatch.setattr(publicacao, "publicar", lambda topico, regs: enviados.append((topico, regs)) or len(regs))
    assert _enviar(cliente, propriedade="Sítio", talhao="T1").status_code == 200
    topico, registros = enviados[0]
    assert topico == streaming.TOPICO_LAUDOS and len(registros) == 2
    resumo = monitor.ciclo_stream(laudos=_mensagens(registros))
    assert resumo.novos == 2 and resumo.rejeitados == 0


def test_broker_fora_do_ar_nao_derruba_o_diagnostico(cliente, dublê, monkeypatch):
    monkeypatch.setenv("AGROSMART_KAFKA", "127.0.0.1:1")
    publicacao.produtor.cache_clear()
    assert _enviar(cliente).status_code == 200
    assert _contar("laudos") == 2


# --------------------------------------------------------------------------- revisão
def test_fila_e_registro_de_revisao(cliente, dublê):
    ids = [x["id_historico"] for x in _enviar(cliente).json()["laudos"]]
    assert {i["id"] for i in cliente.get("/api/revisao/fila").json()["itens"]} == set(ids)
    resposta = cliente.post(f"/api/revisao/{ids[0]}", data={"decisao": "confirmado", "revisor": "Ana"})
    assert resposta.status_code == 200
    assert [i["id"] for i in cliente.get("/api/revisao/fila").json()["itens"]] == [ids[1]]
    assert cliente.get(f"/api/historico/{ids[0]}").json()["revisao"]["revisor"] == "Ana"
    cliente.delete(f"/api/historico/{ids[0]}")
    assert _contar("revisoes") == 0


@pytest.mark.parametrize("dados", [
    {"decisao": "aprovar", "revisor": "Ana"},
    {"decisao": "corrigido", "revisor": "Ana"},
    {"decisao": "corrigido", "revisor": "Ana", "condicao": "doente"},
    {"decisao": "confirmado", "revisor": "   "},
])
def test_revisao_invalida(cliente, dublê, dados):
    id_laudo = _enviar(cliente).json()["laudos"][0]["id_historico"]
    assert cliente.post(f"/api/revisao/{id_laudo}", data=dados).status_code == 400


def test_revisao_de_laudo_inexistente(cliente):
    assert cliente.post("/api/revisao/999", data={"decisao": "confirmado", "revisor": "Ana"}).status_code == 404


# --------------------------------------------------------------------------- segurança
def _basic(usuario, senha):
    return {"Authorization": "Basic " + base64.b64encode(f"{usuario}:{senha}".encode()).decode()}


def test_login_e_perfis(cliente, monkeypatch):
    monkeypatch.setenv("AGROSMART_SENHA", "p1")
    monkeypatch.setenv("AGROSMART_SENHA_AGRONOMO", "a1")
    assert cliente.get("/api/historico").status_code == 401
    assert cliente.get("/api/historico", headers=_basic("produtor", "errada")).status_code == 401
    assert cliente.get("/api/historico", headers=_basic("produtor", "p1")).status_code == 200
    assert cliente.delete("/api/historico", headers=_basic("produtor", "p1")).status_code == 403
    assert cliente.delete("/api/historico", headers=_basic("agronomo", "a1")).status_code == 200


def test_requisicao_de_outro_site_e_recusada(cliente):
    assert cliente.delete("/api/historico", headers={"Origin": "http://outro.example"}).status_code == 403
    assert cliente.delete("/api/historico", headers={"Origin": "http://testserver"}).status_code == 200


def test_upload_grande_demais(cliente, dublê, monkeypatch):
    monkeypatch.setattr(seguranca, "LIMITE_BYTES", 10)
    assert _enviar(cliente).status_code == 413
    assert _contar("laudos") == 0


def test_sem_consentimento_a_foto_nao_sai_do_servidor(cliente, dublê):
    resposta = _enviar(cliente, permitir_externo="false").json()
    assert [x["motor"] for x in resposta["laudos"]] == ["CNN especializado"]
    assert any("não autorizado" in aviso for aviso in resposta["avisos"])


def test_erro_interno_nao_vaza_detalhe(cliente, monkeypatch):
    from src import diagnostico

    def quebrar(*_, **__):
        raise RuntimeError("caminho secreto do servidor")

    monkeypatch.setattr(diagnostico, "analisar_lote", quebrar)
    resposta = _enviar(cliente)
    assert resposta.status_code == 500 and "secreto" not in resposta.text


# --------------------------------------------------------------------------- foto e métricas de campo
def test_avisos_de_qualidade_da_foto():
    ruido = np.random.default_rng(1).integers(40, 220, (400, 400, 3), dtype="uint8")
    assert qualidade_foto.avaliar(Image.fromarray(ruido)) == []
    assert "escura" in " ".join(qualidade_foto.avaliar(Image.new("RGB", (400, 400), (5, 5, 5))))
    assert "foco" in " ".join(qualidade_foto.avaliar(Image.new("RGB", (400, 400), (120, 120, 120))))
    assert "pequena" in " ".join(qualidade_foto.avaliar(Image.new("RGB", (50, 50), (120, 120, 120))))


def test_metricas_de_campo():
    casos = [("a", "a", 0.9), ("a", "b", 0.8), ("b", "b", 0.3), (avaliar_campo.FORA, "a", 0.2)]
    m = avaliar_campo.metricas(casos, 0.6)
    assert m["acuracia_sem_recusa"]["acertos"] == 2
    assert m["acuracia_nos_aceitos"] == {"acertos": 1, "total": 2, "taxa": 0.5}
    assert m["fora_do_catalogo_recusados"]["taxa"] == 1.0
