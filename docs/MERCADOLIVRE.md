# Integração com o Mercado Livre

A primeira integração consulta anúncios do site brasileiro (MLB), sem publicar ou alterar anúncios.

## Configuração

1. Cadastre uma aplicação no portal de desenvolvedores do Mercado Livre.
2. Siga o fluxo OAuth oficial para obter um Access Token válido.
3. Na raiz do projeto, copie `.env.example` para `.env`.
4. Preencha `ML_ACCESS_TOKEN` no arquivo `.env`.
5. Reinicie a API.

Nunca compartilhe o token nem faça commit do arquivo `.env`.

## Busca de anúncios

Com a API ligada, use:

`GET /mercadolivre/buscar?q=fone%20bluetooth&limite=20`

O endpoint retorna preço anunciado, moeda, título, link, vendedor, condição e alguns campos de envio/disponibilidade retornados pela API.

A quantidade disponível exibida no anúncio não deve ser interpretada como vendas realizadas ou demanda comprovada. Os resultados representam uma amostra de anúncios e não garantem cobertura completa do mercado.

Erros:
- 503: token não configurado.
- 502: API externa recusou acesso, limite excedido ou falha de conexão.
- 422: parâmetros inválidos.

A integração não cria anúncios, não compra produtos e não altera a conta do usuário.
