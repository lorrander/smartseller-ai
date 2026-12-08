
from fastapi import FastAPI

from app.database import engine, Base
from app import models

# Criar as tabelas do banco de dados
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartSeller AI",
    description="Sistema inteligente de análise de oportunidades no Mercado Livre.",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "projeto": "SmartSeller AI",
        "status": "online",
        "mensagem": "Bem-vindo ao SmartSeller AI!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
