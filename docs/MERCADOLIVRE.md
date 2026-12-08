# Integração Mercado Livre — OAuth

## Situação

A estrutura OAuth foi preparada e testada localmente. O fluxo real só deve ser habilitado depois que o Mercado Livre aprovar a criação da aplicação e fornecer Client ID e Client Secret.

## Configuração necessária após aprovação

Configure no painel seguro da hospedagem:

- `ML_CLIENT_ID`
- `ML_CLIENT_SECRET`
- `ML_REDIRECT_URI=https://smartseller-ai.onrender.com/oauth/callback`
- `ML_TOKEN_ENCRYPTION_KEY` (a mesma chave usada para criptografar os tokens; nunca gere outra sem migrar os registros existentes)
- `DATABASE_URL` apontando para PostgreSQL persistente

Não coloque segredos no GitHub, README, prints ou conversas.

## Fluxo implementado

1. O usuário abre `/oauth/start`.
2. O servidor gera um estado aleatório, armazena apenas o hash no banco e envia o estado ao navegador em cookie HttpOnly, Secure e SameSite=Lax.
3. O Mercado Livre redireciona para `/oauth/callback`.
4. O servidor compara o estado do callback com o cookie e consome o estado de uso único.
5. O servidor troca o código pelo Access Token e Refresh Token.
6. Os dois tokens são criptografados com Fernet antes de serem salvos.
7. A consulta de anúncios obtém um Access Token válido; perto da expiração, tenta renová-lo e salva o Refresh Token rotacionado.

## Endpoints

- `GET /oauth/start` — iniciar autorização.
- `GET /oauth/callback` — retorno OAuth.
- `GET /mercadolivre/buscar?q=fone%20bluetooth&limite=20` — consulta de anúncios usando a conta conectada.
- `DELETE /oauth/accounts/{account_id}` — remover credenciais salvas.

## Banco de dados e hospedagem

SQLite é o padrão para desenvolvimento local. Para produção, configure PostgreSQL persistente. Não use armazenamento efêmero para guardar Refresh Tokens ou estados OAuth. O bloqueio de linha durante a renovação depende de um banco que implemente `SELECT ... FOR UPDATE`, como PostgreSQL.

## Validação pendente

Ainda falta testar com uma aplicação aprovada: autorização real, troca de código, consulta autenticada, renovação do Refresh Token, falha/expiração e desconexão. Até lá, não declare a integração oficial operacional.
