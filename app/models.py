from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text,
    Boolean, ForeignKey, UniqueConstraint
)
from sqlalchemy.sql import func

from app.database import Base


class Produto(Base):
    __tablename__ = "produtos"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False)
    descricao = Column(String(500), nullable=True)
    categoria = Column(String(100), nullable=True)
    codigo = Column(String(100), unique=True, nullable=True)
    criado_em = Column(DateTime(timezone=True), server_default=func.now())


class Fornecedor(Base):
    __tablename__ = "fornecedores"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False, index=True)
    site_url = Column(String(300), nullable=True)
    contato = Column(String(150), nullable=True)
    reputacao = Column(Float, nullable=True)
    observacoes = Column(Text, nullable=True)
    criado_em = Column(DateTime(timezone=True), server_default=func.now())


class OfertaFornecedor(Base):
    __tablename__ = "ofertas_fornecedores"
    __table_args__ = (UniqueConstraint("produto_id", "fornecedor_id", name="uq_produto_fornecedor"),)
    id = Column(Integer, primary_key=True, index=True)
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)
    fornecedor_id = Column(Integer, ForeignKey("fornecedores.id"), nullable=False)
    preco_compra = Column(Float, nullable=False)
    disponivel = Column(Boolean, default=True, nullable=False)
    prazo_entrega_dias = Column(Integer, nullable=True)
    atualizado_em = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class HistoricoPrecoFornecedor(Base):
    __tablename__ = "historico_precos_fornecedores"
    id = Column(Integer, primary_key=True, index=True)
    oferta_id = Column(Integer, ForeignKey("ofertas_fornecedores.id"), nullable=False)
    preco_compra = Column(Float, nullable=False)
    registrado_em = Column(DateTime(timezone=True), server_default=func.now())


class MercadoLivreOAuthState(Base):
    __tablename__ = "mercadolivre_oauth_states"
    id = Column(Integer, primary_key=True, index=True)
    state_hash = Column(String(64), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    consumed_at = Column(DateTime(timezone=True), nullable=True)
    criado_em = Column(DateTime(timezone=True), server_default=func.now())


class MercadoLivreCredential(Base):
    __tablename__ = "mercadolivre_credentials"
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(String(80), unique=True, nullable=False, index=True)
    access_token_encrypted = Column(Text, nullable=False)
    refresh_token_encrypted = Column(Text, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
