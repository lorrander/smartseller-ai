from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class ProdutoCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=150)
    descricao: Optional[str] = None
    categoria: Optional[str] = None
    codigo: Optional[str] = None


class ProdutoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    descricao: Optional[str] = None
    categoria: Optional[str] = None
    codigo: Optional[str] = None


class FornecedorCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=150)
    site_url: Optional[str] = Field(default=None, max_length=300)
    contato: Optional[str] = Field(default=None, max_length=150)
    reputacao: Optional[float] = Field(default=None, ge=0, le=5)
    observacoes: Optional[str] = None


class FornecedorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    site_url: Optional[str] = None
    contato: Optional[str] = None
    reputacao: Optional[float] = None
    observacoes: Optional[str] = None


class OfertaFornecedorCreate(BaseModel):
    produto_id: int = Field(..., gt=0)
    fornecedor_id: int = Field(..., gt=0)
    preco_compra: float = Field(..., gt=0)
    disponivel: bool = True
    prazo_entrega_dias: Optional[int] = Field(default=None, ge=0)


class OfertaFornecedorUpdate(BaseModel):
    preco_compra: float = Field(..., gt=0)
    disponivel: bool
    prazo_entrega_dias: Optional[int] = Field(default=None, ge=0)


class OfertaFornecedorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    produto_id: int
    fornecedor_id: int
    preco_compra: float
    disponivel: bool
    prazo_entrega_dias: Optional[int] = None


class HistoricoPrecoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    oferta_id: int
    preco_compra: float
    registrado_em: Optional[datetime] = None



from decimal import Decimal


class PrecificacaoRequest(BaseModel):
    preco_venda: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    preco_compra: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    frete_compra: Decimal = Field(default=Decimal("0"), ge=0, max_digits=12, decimal_places=2)
    taxa_percentual: Decimal = Field(default=Decimal("0"), ge=0, le=100, max_digits=5, decimal_places=2)
    tarifa_fixa: Decimal = Field(default=Decimal("0"), ge=0, max_digits=12, decimal_places=2)
    frete_venda: Decimal = Field(default=Decimal("0"), ge=0, max_digits=12, decimal_places=2)
    embalagem: Decimal = Field(default=Decimal("0"), ge=0, max_digits=12, decimal_places=2)
    outros_custos: Decimal = Field(default=Decimal("0"), ge=0, max_digits=12, decimal_places=2)
    imposto_percentual: Decimal = Field(default=Decimal("0"), ge=0, le=100, max_digits=5, decimal_places=2)
    margem_desejada_percentual: Decimal | None = Field(
        default=None, ge=0, lt=100, max_digits=5, decimal_places=2
    )


class PrecificacaoResponse(BaseModel):
    preco_venda: Decimal
    preco_compra: Decimal
    custos_fixos: Decimal
    taxa_marketplace_valor: Decimal
    imposto_valor: Decimal
    custo_total: Decimal
    lucro_liquido: Decimal
    margem_percentual: Decimal
    preco_equilibrio: Decimal
    preco_alvo_margem: Decimal | None = None
    rentavel: bool
