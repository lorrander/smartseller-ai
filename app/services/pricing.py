from decimal import Decimal, ROUND_HALF_UP

CENTAVO = Decimal("0.01")
ZERO = Decimal("0")


def moeda(valor: Decimal) -> Decimal:
    return valor.quantize(CENTAVO, rounding=ROUND_HALF_UP)


def calcular_precificacao(dados) -> dict:
    """Calcula custos, taxas, lucro, margem e preço de equilíbrio.

    Percentuais e tarifas são informados pelo usuário; nenhuma taxa do
    marketplace é presumida ou atualizada automaticamente.
    """
    preco_venda = Decimal(dados.preco_venda)
    preco_compra = Decimal(dados.preco_compra)
    frete_compra = Decimal(dados.frete_compra)
    taxa_percentual = Decimal(dados.taxa_percentual)
    tarifa_fixa = Decimal(dados.tarifa_fixa)
    frete_venda = Decimal(dados.frete_venda)
    embalagem = Decimal(dados.embalagem)
    outros_custos = Decimal(dados.outros_custos)
    imposto_percentual = Decimal(dados.imposto_percentual)

    percentual_variavel = (taxa_percentual + imposto_percentual) / Decimal("100")
    if percentual_variavel >= Decimal("1"):
        raise ValueError("A soma das taxas percentuais deve ser menor que 100%.")

    custos_fixos = (
        preco_compra + frete_compra + tarifa_fixa
        + frete_venda + embalagem + outros_custos
    )
    taxa_marketplace_valor = preco_venda * taxa_percentual / Decimal("100")
    imposto_valor = preco_venda * imposto_percentual / Decimal("100")
    custo_total = custos_fixos + taxa_marketplace_valor + imposto_valor
    lucro_liquido = preco_venda - custo_total
    margem_percentual = (lucro_liquido / preco_venda) * Decimal("100")

    preco_equilibrio = custos_fixos / (Decimal("1") - percentual_variavel)

    margem_desejada = dados.margem_desejada_percentual
    preco_alvo = None
    if margem_desejada is not None:
        margem_desejada_decimal = Decimal(margem_desejada) / Decimal("100")
        denominador = Decimal("1") - percentual_variavel - margem_desejada_decimal
        if denominador <= ZERO:
            raise ValueError(
                "A margem desejada somada às taxas deve ser menor que 100%."
            )
        preco_alvo = custos_fixos / denominador

    return {
        "preco_venda": moeda(preco_venda),
        "preco_compra": moeda(preco_compra),
        "custos_fixos": moeda(custos_fixos),
        "taxa_marketplace_valor": moeda(taxa_marketplace_valor),
        "imposto_valor": moeda(imposto_valor),
        "custo_total": moeda(custo_total),
        "lucro_liquido": moeda(lucro_liquido),
        "margem_percentual": moeda(margem_percentual),
        "preco_equilibrio": moeda(preco_equilibrio),
        "preco_alvo_margem": moeda(preco_alvo) if preco_alvo is not None else None,
        "rentavel": lucro_liquido > ZERO,
    }
