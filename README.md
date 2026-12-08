# SmartSeller AI

Plataforma semiautomatica para analisar oportunidades de revenda, inicialmente focada no Mercado Livre.

## Objetivo

Ajudar a comparar anuncios do Mercado Livre com ofertas de fornecedores e calcular custos, lucro estimado e margem. O sistema apoia a tomada de decisao: compras, publicacoes e qualquer acao comercial permanecem sob aprovacao humana.

## Tecnologias

- Python
- FastAPI e Uvicorn
- SQLAlchemy
- SQLite
- Pydantic
- HTTPX
- Pytest

## Funcionalidades implementadas

- API com verificacao de saude em `/health`.
- Cadastro, consulta, atualizacao e exclusao de produtos.
- Cadastro, consulta, atualizacao e exclusao de fornecedores.
- Cadastro e consulta de ofertas de fornecedores.
- Historico de alteracoes de preco de compra.
- Simulacao de precificacao com custos, taxas informadas pelo usuario, lucro, margem e preco de equilibrio.
- Estrutura inicial de consulta de anuncios do Mercado Livre pela API.

## Executar localmente (Windows / PowerShell)

1. Abra a pasta do projeto no terminal.
2. Ative o ambiente virtual:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

3. Instale as dependencias, se necessario:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Inicie a API:

   ```powershell
   uvicorn app.main:app --reload
   ```

5. Abra a documentacao interativa:

   `http://127.0.0.1:8000/docs`

## Testes

Com o ambiente virtual ativado:

```powershell
python -m pytest -q
```

## Integracao com o Mercado Livre

A rota inicial de consulta e:

`GET /mercadolivre/buscar?q=fone%20bluetooth&limite=20`

A integracao depende de uma aplicacao autorizada no portal de desenvolvedores e de um Access Token valido. O acesso ao DevCenter e a criacao da aplicacao ainda estao pendentes de liberacao para a conta do desenvolvedor. O fluxo OAuth completo e o gerenciamento seguro de renovacao de tokens ainda precisam ser implementados.

Consulte [docs/MERCADOLIVRE.md](docs/MERCADOLIVRE.md) para configuracao e limitacoes.

A quantidade disponivel em um anuncio nao representa vendas realizadas nem comprova demanda. Os resultados sao uma amostra de anuncios e nao garantem cobertura completa do mercado.

## Seguranca

- O arquivo `.env`, ambientes virtuais e bancos locais nao devem ser versionados.
- Use `.env.example` apenas para documentar nomes de variaveis, nunca para guardar credenciais reais.
- Nunca compartilhe Client Secret, Access Token ou Refresh Token.
- A primeira integracao deve usar somente permissao de leitura.
- O sistema nao publica anuncios, nao compra produtos e nao altera a conta do usuario.

## Estado do projeto

Projeto em desenvolvimento. A API, os cadastros principais, a simulacao de precificacao e os primeiros testes estao implementados. A integracao oficial com o Mercado Livre depende da liberacao do DevCenter, da criacao da aplicacao e da implementacao/autorizacao OAuth.
