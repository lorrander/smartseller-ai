# SmartSeller AI

Plataforma semiautomatica para analisar oportunidades de revenda, inicialmente focada no Mercado Livre.

## Objetivo

Ajudar a comparar ofertas de fornecedores com precos de mercado e calcular custos, lucro liquido e margem. Compras e publicacoes permanecem sujeitas a aprovacao humana.

## Tecnologias

- Python 3.14
- FastAPI e Uvicorn
- SQLAlchemy
- SQLite
- Pytest

## Ambiente local

1. Clone o repositorio.
2. Crie e ative um ambiente virtual Python.
3. Instale as dependencias:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Inicie a API:

   ```powershell
   uvicorn app.main:app --reload
   ```

5. Acesse a documentacao interativa em http://127.0.0.1:8000/docs.

## Estado atual

Este projeto esta em desenvolvimento inicial. A estrutura da API, a conexao SQLite e o modelo inicial de Produto foram criados. As rotas CRUD, os calculos comerciais e a integracao autorizada com o Mercado Livre ainda precisam ser implementados e testados.

## Configuracao e seguranca

- O ambiente virtual (`venv/`), bancos locais (`*.db`) e arquivo `.env` nao devem ser versionados.
- Use `.env.example` apenas para documentar nomes de variaveis, sem credenciais reais.
- Nunca publique tokens, senhas ou chaves de API.
