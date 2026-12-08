# SmartSeller AI

Plataforma semiautomática para analisar oportunidades de revenda, inicialmente focada no Mercado Livre.

## Apresentação pública

- Página do projeto: https://smartseller-ai.onrender.com/
- Documentação interativa da API: https://smartseller-ai.onrender.com/docs
- Verificação de saúde: https://smartseller-ai.onrender.com/health

## Objetivo

Ajudar a comparar anúncios do Mercado Livre com ofertas de fornecedores e calcular custos, lucro estimado e margem. O sistema apoia a tomada de decisão: compras, publicações e qualquer ação comercial permanecem sob aprovação humana.

## Funcionalidades implementadas

- Página pública de apresentação em /.
- API com verificação de saúde em /health.
- Cadastro, consulta, atualização e exclusão de produtos e fornecedores.
- Cadastro e consulta de ofertas de fornecedores e histórico de preços.
- Simulação de precificação com custos, taxas informadas pelo usuário, lucro, margem e preço de equilíbrio.
- Estrutura inicial de consulta de anúncios do Mercado Livre em /mercadolivre/buscar.

## OAuth Mercado Livre — estado atual

- /oauth/start: prepara o redirecionamento de autorização quando as variáveis de configuração estiverem presentes.
- /oauth/callback: recebe a resposta, valida um state assinado com prazo de validade e não exibe nem registra o código de autorização.
- A troca do código por Access Token e Refresh Token ainda não está implementada.
- O armazenamento persistente e seguro dos tokens ainda precisa ser configurado.
- Não iniciar a autorização real nem declarar a integração concluída até finalizar essas etapas e testar com uma aplicação liberada pelo Mercado Livre.

### Variáveis de ambiente previstas

Consulte .env.example para os nomes. Configure valores reais somente no painel seguro da hospedagem; nunca os envie pelo chat ou faça commit do arquivo .env.

- ML_CLIENT_ID
- ML_CLIENT_SECRET
- ML_REDIRECT_URI
- OAUTH_STATE_SECRET
- ML_ACCESS_TOKEN (usado pela consulta atual, até o gerenciamento OAuth completo ser implementado)

O Redirect URI planejado é https://smartseller-ai.onrender.com/oauth/callback. Só deve ser cadastrado no DevCenter depois de a rota estar publicada e o restante do fluxo OAuth ser finalizado.

## Executar localmente (Windows / PowerShell)

1. Abra a pasta do projeto no terminal.
2. Ative o ambiente virtual: .\\venv\\Scripts\\Activate.ps1
3. Instale as dependências: python -m pip install -r requirements.txt
4. Inicie a API: uvicorn app.main:app --reload
5. Abra http://127.0.0.1:8000/ ou http://127.0.0.1:8000/docs.

## Testes

Execute: python -m pytest -q

## Segurança e limitações

- O arquivo .env, ambientes virtuais e bancos locais não devem ser versionados.
- Nunca compartilhe Client Secret, Access Token ou Refresh Token.
- A primeira integração deve usar somente permissão de leitura.
- O sistema não publica anúncios, não compra produtos e não altera a conta do usuário.
- A quantidade disponível em um anúncio não representa vendas realizadas nem comprova demanda.
- O banco SQLite local não é armazenamento persistente adequado para produção no serviço gratuito atual.

## Estado do projeto

Projeto em desenvolvimento. A API, os cadastros principais, a simulação de precificação, a página pública e a estrutura inicial de OAuth estão implementados. A integração oficial depende da liberação do DevCenter, da criação da aplicação, da troca OAuth de códigos por tokens e do armazenamento persistente e seguro.
