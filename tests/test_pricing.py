from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import PrecificacaoRequest
from app.services.pricing import calcular_precificacao


def test_calculo_completo():
    dados = PrecificacaoRequest(
        preco_venda="100.00",
        preco_compra="50.00",
        frete_compra="5.00",
        taxa_percentual="12.00",
        tarifa_fixa="6.00",
        frete_venda="4.00",
        embalagem="2.00",
        outros_custos="1.00",
        imposto_percentual="5.00",
        margem_desejada_percentual="20.00",
    )

    resultado = calcular_precificacao(dados)

    assert resultado["custos_fixos"] == Decimal("68.00")
    assert resultado["taxa_marketplace_valor"] == Decimal("12.00")
    assert resultado["imposto_valor"] == Decimal("5.00")
    assert resultado["custo_total"] == Decimal("85.00")
    assert resultado["lucro_liquido"] == Decimal("15.00")
    assert resultado["margem_percentual"] == Decimal("15.00")
    assert resultado["preco_equilibrio"] == Decimal("81.93")
    assert resultado["rentavel"] is True
    assert resultado["preco_alvo_margem"] == Decimal("107.94")


def test_prejuizo_quando_custos_superam_venda():
    dados = PrecificacaoRequest(
        preco_venda="50.00",
        preco_compra="60.00",
    )
    resultado = calcular_precificacao(dados)

    assert resultado["lucro_liquido"] == Decimal("-10.00")
    assert resultado["rentavel"] is False


def test_nao_aceita_taxas_que_impossibilitam_equilibrio():
    dados = PrecificacaoRequest(
        preco_venda="100.00",
        preco_compra="10.00",
        taxa_percentual="70.00",
        imposto_percentual="30.00",
    )
    with pytest.raises(ValueError):
        calcular_precificacao(dados)


def test_endpoint_precificacao():
    cliente = TestClient(app)
    resposta = cliente.post(
        "/precificacao/simular",
        json={
            "preco_venda": "100.00",
            "preco_compra": "50.00",
            "frete_compra": "5.00",
            "taxa_percentual": "12.00",
            "tarifa_fixa": "6.00",
            "frete_venda": "4.00",
            "embalagem": "2.00",
            "outros_custos": "1.00",
            "imposto_percentual": "5.00",
            "margem_desejada_percentual": "20.00"
        }
    )

    assert resposta.status_code == 200
    assert resposta.json()["lucro_liquido"] == "15.00"
