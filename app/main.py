from fastapi import FastAPI, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import engine, Base, get_db
from app import models, schemas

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
    return {"status": "healthy"}


# CADASTRAR PRODUTO
@app.post("/produtos", response_model=schemas.ProdutoResponse,
          status_code=status.HTTP_201_CREATED)
def cadastrar_produto(produto: schemas.ProdutoCreate, db: Session = Depends(get_db)):
    novo_produto = models.Produto(**produto.model_dump())
    db.add(novo_produto)
    try:
        db.commit()
        db.refresh(novo_produto)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,
                            detail="Já existe um produto cadastrado com este código.")
    return novo_produto


@app.get("/produtos", response_model=list[schemas.ProdutoResponse])
def listar_produtos(db: Session = Depends(get_db)):
    return db.query(models.Produto).all()


@app.get("/produtos/{produto_id}", response_model=schemas.ProdutoResponse)
def consultar_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    return produto


@app.delete("/produtos/{produto_id}")
def excluir_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    db.delete(produto)
    db.commit()
    return {"mensagem": "Produto excluído com sucesso."}


@app.put("/produtos/{produto_id}", response_model=schemas.ProdutoResponse)
def atualizar_produto(produto_id: int, dados: schemas.ProdutoCreate,
                      db: Session = Depends(get_db)):
    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    for campo, valor in dados.model_dump().items():
        setattr(produto, campo, valor)
    try:
        db.commit()
        db.refresh(produto)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,
                            detail="Já existe outro produto cadastrado com este código.")
    return produto


# FORNECEDORES
@app.post("/fornecedores", response_model=schemas.FornecedorResponse,
          status_code=status.HTTP_201_CREATED)
def cadastrar_fornecedor(fornecedor: schemas.FornecedorCreate,
                         db: Session = Depends(get_db)):
    novo_fornecedor = models.Fornecedor(**fornecedor.model_dump())
    db.add(novo_fornecedor)
    db.commit()
    db.refresh(novo_fornecedor)
    return novo_fornecedor


@app.get("/fornecedores", response_model=list[schemas.FornecedorResponse])
def listar_fornecedores(db: Session = Depends(get_db)):
    return db.query(models.Fornecedor).order_by(models.Fornecedor.nome).all()


@app.get("/fornecedores/{fornecedor_id}", response_model=schemas.FornecedorResponse)
def consultar_fornecedor(fornecedor_id: int, db: Session = Depends(get_db)):
    fornecedor = db.query(models.Fornecedor).filter(
        models.Fornecedor.id == fornecedor_id
    ).first()
    if fornecedor is None:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado.")
    return fornecedor


@app.put("/fornecedores/{fornecedor_id}", response_model=schemas.FornecedorResponse)
def atualizar_fornecedor(fornecedor_id: int, dados: schemas.FornecedorCreate,
                         db: Session = Depends(get_db)):
    fornecedor = db.query(models.Fornecedor).filter(
        models.Fornecedor.id == fornecedor_id
    ).first()
    if fornecedor is None:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado.")
    for campo, valor in dados.model_dump().items():
        setattr(fornecedor, campo, valor)
    db.commit()
    db.refresh(fornecedor)
    return fornecedor


@app.delete("/fornecedores/{fornecedor_id}")
def excluir_fornecedor(fornecedor_id: int, db: Session = Depends(get_db)):
    fornecedor = db.query(models.Fornecedor).filter(
        models.Fornecedor.id == fornecedor_id
    ).first()
    if fornecedor is None:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado.")
    db.delete(fornecedor)
    db.commit()
    return {"mensagem": "Fornecedor excluído com sucesso."}


# OFERTAS DE FORNECEDORES
@app.post("/ofertas", response_model=schemas.OfertaFornecedorResponse,
          status_code=status.HTTP_201_CREATED)
def cadastrar_oferta(dados: schemas.OfertaFornecedorCreate,
                     db: Session = Depends(get_db)):
    produto = db.query(models.Produto).filter(
        models.Produto.id == dados.produto_id
    ).first()
    fornecedor = db.query(models.Fornecedor).filter(
        models.Fornecedor.id == dados.fornecedor_id
    ).first()
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    if fornecedor is None:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado.")
    oferta_existente = db.query(models.OfertaFornecedor).filter(
        models.OfertaFornecedor.produto_id == dados.produto_id,
        models.OfertaFornecedor.fornecedor_id == dados.fornecedor_id
    ).first()
    if oferta_existente:
        raise HTTPException(status_code=409,
                            detail="Já existe uma oferta deste fornecedor para este produto.")
    oferta = models.OfertaFornecedor(**dados.model_dump())
    db.add(oferta)
    db.commit()
    db.refresh(oferta)
    db.add(models.HistoricoPrecoFornecedor(
        oferta_id=oferta.id, preco_compra=oferta.preco_compra
    ))
    db.commit()
    db.refresh(oferta)
    return oferta


@app.get("/ofertas", response_model=list[schemas.OfertaFornecedorResponse])
def listar_ofertas(produto_id: int | None = None, fornecedor_id: int | None = None,
                   db: Session = Depends(get_db)):
    consulta = db.query(models.OfertaFornecedor)
    if produto_id is not None:
        consulta = consulta.filter(models.OfertaFornecedor.produto_id == produto_id)
    if fornecedor_id is not None:
        consulta = consulta.filter(models.OfertaFornecedor.fornecedor_id == fornecedor_id)
    return consulta.order_by(models.OfertaFornecedor.preco_compra).all()


@app.put("/ofertas/{oferta_id}", response_model=schemas.OfertaFornecedorResponse)
def atualizar_oferta(oferta_id: int, dados: schemas.OfertaFornecedorUpdate,
                     db: Session = Depends(get_db)):
    oferta = db.query(models.OfertaFornecedor).filter(
        models.OfertaFornecedor.id == oferta_id
    ).first()
    if oferta is None:
        raise HTTPException(status_code=404, detail="Oferta não encontrada.")
    preco_mudou = dados.preco_compra != oferta.preco_compra
    oferta.preco_compra = dados.preco_compra
    oferta.disponivel = dados.disponivel
    oferta.prazo_entrega_dias = dados.prazo_entrega_dias
    if preco_mudou:
        db.add(models.HistoricoPrecoFornecedor(
            oferta_id=oferta.id, preco_compra=dados.preco_compra
        ))
    db.commit()
    db.refresh(oferta)
    return oferta


@app.get("/ofertas/{oferta_id}/historico",
         response_model=list[schemas.HistoricoPrecoResponse])
def historico_precos(oferta_id: int, db: Session = Depends(get_db)):
    oferta = db.query(models.OfertaFornecedor).filter(
        models.OfertaFornecedor.id == oferta_id
    ).first()
    if oferta is None:
        raise HTTPException(status_code=404, detail="Oferta não encontrada.")
    return db.query(models.HistoricoPrecoFornecedor).filter(
        models.HistoricoPrecoFornecedor.oferta_id == oferta_id
    ).order_by(models.HistoricoPrecoFornecedor.registrado_em).all()


# PRECIFICACAO
@app.post("/precificacao/simular", response_model=schemas.PrecificacaoResponse)
def simular_precificacao(dados: schemas.PrecificacaoRequest):
    from app.services.pricing import calcular_precificacao
    try:
        return calcular_precificacao(dados)
    except ValueError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


# INTEGRACAO DE CONSULTA AO MERCADO LIVRE
@app.get("/mercadolivre/buscar")
def buscar_anuncios_mercado_livre(
    q: str = Query(..., min_length=2, max_length=100),
    limite: int = Query(default=20, ge=1, le=50)
):
    from app.integrations.mercadolivre import (
        buscar_anuncios, MercadoLivreConfigError, MercadoLivreAPIError
    )
    try:
        return buscar_anuncios(q, limite)
    except MercadoLivreConfigError as erro:
        raise HTTPException(status_code=503, detail=str(erro))
    except ValueError as erro:
        raise HTTPException(status_code=422, detail=str(erro))
    except MercadoLivreAPIError as erro:
        raise HTTPException(status_code=502, detail=str(erro))
