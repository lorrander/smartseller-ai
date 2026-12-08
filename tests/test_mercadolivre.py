from app.integrations.mercadolivre import normalizar_anuncio


def test_normalizar_anuncio_completo():
    item = {
        "id": "MLB123",
        "title": "Fone Bluetooth",
        "price": 99.9,
        "currency_id": "BRL",
        "permalink": "https://produto.mercadolivre.com.br/MLB123",
        "seller": {"id": 456},
        "condition": "new",
        "shipping": {"free_shipping": True},
        "available_quantity": 50,
        "category_id": "MLB1234",
        "thumbnail": "https://img.example/item.jpg",
    }
    resultado = normalizar_anuncio(item)
    assert resultado["id"] == "MLB123"
    assert resultado["titulo"] == "Fone Bluetooth"
    assert resultado["preco"] == 99.9
    assert resultado["moeda"] == "BRL"
    assert resultado["vendedor_id"] == 456
    assert resultado["frete_gratis"] is True
    assert resultado["quantidade_disponivel_referencial"] == 50


def test_normalizar_anuncio_com_campos_ausentes():
    resultado = normalizar_anuncio({"id": "MLB999", "title": "Produto"})
    assert resultado["id"] == "MLB999"
    assert resultado["preco"] is None
    assert resultado["frete_gratis"] is None
