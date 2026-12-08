# SmartSeller AI

Plataforma semiautomática para analisar oportunidades de revenda, inicialmente focada no Mercado Livre.

## Links públicos

- Site: https://smartseller-ai.onrender.com/
- Documentação da API: https://smartseller-ai.onrender.com/docs
- Saúde: https://smartseller-ai.onrender.com/health

## Funcionalidades

- Cadastro e consulta de produtos e fornecedores.
- Registro de ofertas de fornecedores e histórico de preços.
- Simulação de custos, lucro, margem e preço de equilíbrio.
- Estrutura de consulta de anúncios do Mercado Livre.
- Fluxo OAuth inicial com estado de uso único, cookie seguro e armazenamento criptografado dos tokens.

## OAuth Mercado Livre

O código local inclui:

- `GET /oauth/start`: inicia autorização e grava o hash do estado no banco.
- `GET /oauth/callback`: valida o estado com o cookie do navegador, consome o estado uma única vez e troca o código por tokens.
- Tokens Access e Refresh criptografados com Fernet antes de serem persistidos.
- Renovação do Access Token quando estiver próximo de expirar, guardando o novo Refresh Token retornado.
- `GET /mercadolivre/buscar`: utiliza o token salvo/renovado.
- `DELETE /oauth/accounts/{account_id}`: remove a credencial armazenada.

**Atenção:** esta etapa está preparada e testada localmente, mas ainda não foi validada com credenciais reais aprovadas pelo Mercado Livre. Não execute o fluxo real antes de a aplicação ser liberada e configurada.

### Variáveis de ambiente

Configure no ambiente local em `.env` ou no painel de variáveis do serviço de hospedagem:

- `ML_CLIENT_ID`: fornecido pelo DevCenter após a criação da aplicação.
- `ML_CLIENT_SECRET`: segredo privado da aplicação.
- `ML_REDIRECT_URI`: `https://smartseller-ai.onrender.com/oauth/callback`.
- `ML_TOKEN_ENCRYPTION_KEY`: chave Fernet gerada uma vez e guardada em segredo.
- `DATABASE_URL`: URL do banco persistente; localmente pode usar SQLite.

Nunca envie Client Secret, tokens ou chave Fernet pelo chat. Nunca faça commit do arquivo `.env`.

### Banco de dados

O projeto usa SQLite localmente por padrão. Para hospedagem, configure PostgreSQL por `DATABASE_URL`. O disco do serviço gratuito do Render pode ser efêmero; não confie nele para guardar estados OAuth ou credenciais de forma duradoura. Configure um banco PostgreSQL persistente antes de publicar a integração real.

### Escopo e segurança

- A integração inicial deve solicitar apenas permissões de leitura.
- O projeto não publica anúncios, não compra produtos e não altera a conta do usuário.
- A quantidade disponível em um anúncio não comprova vendas nem demanda.
- A rotação do Refresh Token precisa ser mantida: após cada renovação, persista o token novo imediatamente.
- Em produção, use PostgreSQL para que os bloqueios de linha evitem duas renovações concorrentes do mesmo Refresh Token.
- A primeira validação real deve ser feita com uma única conta autorizada.

## Desenvolvimento local (Windows / PowerShell)

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Abra `http://127.0.0.1:8000/` ou `http://127.0.0.1:8000/docs`.

## Testes

```powershell
python -m pytest -q
```

## Estado do projeto

Página pública e API publicadas anteriormente. A estrutura OAuth foi implementada e testada localmente. A integração oficial ainda depende da aprovação no DevCenter, da configuração das credenciais no serviço, de um banco persistente e de testes reais de autorização e renovação.
