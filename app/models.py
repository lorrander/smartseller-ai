
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func

from app.database import Base


class Produto(Base):
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False)
    descricao = Column(String(500), nullable=True)
    categoria = Column(String(100), nullable=True)
    codigo = Column(String(100), unique=True, nullable=True)

    criado_em = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
