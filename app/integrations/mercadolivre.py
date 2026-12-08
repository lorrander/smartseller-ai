import os

import httpx
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.mercadolibre.com"
SITE_ID = "MLB"


class MercadoLivreConfigError(Exception):
    pass


class MercadoLivreAPIError(Exception):
    pass


def normalizar_anuncio(item: dict) -> dict:
    """Seleciona campos úteis para análise de concorrência."""
    shipping = item.get("shipping") or {}
    seller = item.get("seller") or {}
    return {
        "id": item.get("id"),
        "titulo": item.get("title"),
        "preco": item.get("price"),
        "moeda": item.get("currency_id"),
        "url": item.get("permalink"),
        "vendedor_id": seller.get("id"),
        "condicao": item.get("condition"),
        "frete_gratis": shipping.get("free_shipping"),
        "quantidade_disponivel_referencial": item.get("available_quantity"),
        "categoria_id": item.get("category_id"),
        "thumbnail": item.get("thumbnail"),
    }


def buscar_anuncios(termo: str, limite: int = 20) -> dict:
    token = os.getenv("ML_ACCESS_TOKEN", "").strip()
    if not token:
        raise MercadoLivreConfigError(
            "Integração não configurada. Defina ML_ACCESS_TOKEN no arquivo .env."
        )
    if not termo or not termo.strip():
        raise ValueError("Informe um termo de busca.")

    limite = max(1, min(limite, 50))
    url = f"{BASE_URL}/sites/{SITE_ID}/search"
    headers = {"Authorization": f"Bearer {token}"}
    params = {"q": termo.strip(), "limit": limite}

    try:
        with httpx.Client(timeout=20.0) as client:
            resposta = client.get(url, headers=headers, params=params)
            resposta.raise_for_status()
            payload = resposta.json()
    except httpx.HTTPStatusError as erro:
        status_code = erro.response.status_code
        if status_code in (401, 403):
            raise MercadoLivreAPIError(
                "Mercado Livre recusou a autenticação ou o acesso. "
                "Verifique o token, as permissões e o cadastro da aplicação."
            ) from erro
        if status_code == 429:
            raise MercadoLivreAPIError(
                "Limite de requisições atingido. Aguarde antes de tentar novamente."
            ) from erro
        raise MercadoLivreAPIError(
            f"Mercado Livre retornou HTTP {status_code}."
        ) from erro
    except httpx.RequestError as erro:
        raise MercadoLivreAPIError(
            "Não foi possível conectar à API do Mercado Livre."
        ) from erro

    resultados = payload.get("results", [])
    return {
        "site": SITE_ID,
        "termo": termo.strip(),
        "total_encontrado": payload.get("paging", {}).get("total", len(resultados)),
        "resultados_retornados": len(resultados),
        "anuncios": [normalizar_anuncio(item) for item in resultados],
    }
