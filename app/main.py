
import secrets

from fastapi import FastAPI, Depends, HTTPException, status, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import engine, Base, get_db
from app import models, schemas
from app.web import LANDING_PAGE, oauth_result_page
from app.integrations.oauth import (
    OAuthConfigurationError, OAuthExchangeError,
    create_authorization_url, consume_authorization_state,
    exchange_authorization_code, get_access_token, disconnect_account,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartSeller AI",
    description="Sistema inteligente de análise de oportunidades no Mercado Livre.",
    version="0.3.0",
)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return LANDING_PAGE


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/produtos", response_model=schemas.ProdutoResponse, status_code=status.HTTP_201_CREATED)
def cadastrar_produto(produto: schemas.ProdutoCreate, db: Session = Depends(get_db)):
    novo = models.Produto(**produto.model_dump())
    db.add(novo)
    try:
        db.commit()
        db.refresh(novo)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Já existe um produto cadastrado com este código.")
    return novo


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
def atualizar_produto(produto_id: int, dados: schemas.ProdutoCreate, db: Session = Depends(get_db)):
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
        raise HTTPException(status_code=409, detail="Já existe outro produto cadastrado com este código.")
    return produto


@app.post("/fornecedores", response_model=schemas.FornecedorResponse, status_code=status.HTTP_201_CREATED)
def cadastrar_fornecedor(fornecedor: schemas.FornecedorCreate, db: Session = Depends(get_db)):
    novo = models.Fornecedor(**fornecedor.model_dump())
    db.add(novo)
    db.commit()
    db.refresh(novo)
    return novo


@app.get("/fornecedores", response_model=list[schemas.FornecedorResponse])
def listar_fornecedores(db: Session = Depends(get_db)):
    return db.query(models.Fornecedor).order_by(models.Fornecedor.nome).all()


@app.get("/fornecedores/{fornecedor_id}", response_model=schemas.FornecedorResponse)
def consultar_fornecedor(fornecedor_id: int, db: Session = Depends(get_db)):
    fornecedor = db.query(models.Fornecedor).filter(models.Fornecedor.id == fornecedor_id).first()
    if fornecedor is None:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado.")
    return fornecedor


@app.put("/fornecedores/{fornecedor_id}", response_model=schemas.FornecedorResponse)
def atualizar_fornecedor(fornecedor_id: int, dados: schemas.FornecedorCreate, db: Session = Depends(get_db)):
    fornecedor = db.query(models.Fornecedor).filter(models.Fornecedor.id == fornecedor_id).first()
    if fornecedor is None:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado.")
    for campo, valor in dados.model_dump().items():
        setattr(fornecedor, campo, valor)
    db.commit()
    db.refresh(fornecedor)
    return fornecedor


@app.delete("/fornecedores/{fornecedor_id}")
def excluir_fornecedor(fornecedor_id: int, db: Session = Depends(get_db)):
    fornecedor = db.query(models.Fornecedor).filter(models.Fornecedor.id == fornecedor_id).first()
    if fornecedor is None:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado.")
    db.delete(fornecedor)
    db.commit()
    return {"mensagem": "Fornecedor excluído com sucesso."}


@app.post("/ofertas", response_model=schemas.OfertaFornecedorResponse, status_code=status.HTTP_201_CREATED)
def cadastrar_oferta(dados: schemas.OfertaFornecedorCreate, db: Session = Depends(get_db)):
    produto = db.query(models.Produto).filter(models.Produto.id == dados.produto_id).first()
    fornecedor = db.query(models.Fornecedor).filter(models.Fornecedor.id == dados.fornecedor_id).first()
    if produto is None or fornecedor is None:
        raise HTTPException(status_code=404, detail="Produto ou fornecedor não encontrado.")
    existente = db.query(models.OfertaFornecedor).filter(
        models.OfertaFornecedor.produto_id == dados.produto_id,
        models.OfertaFornecedor.fornecedor_id == dados.fornecedor_id,
    ).first()
    if existente:
        raise HTTPException(status_code=409, detail="Já existe uma oferta deste fornecedor para este produto.")
    oferta = models.OfertaFornecedor(**dados.model_dump())
    db.add(oferta)
    db.commit()
    db.refresh(oferta)
    db.add(models.HistoricoPrecoFornecedor(oferta_id=oferta.id, preco_compra=oferta.preco_compra))
    db.commit()
    db.refresh(oferta)
    return oferta


@app.get("/ofertas", response_model=list[schemas.OfertaFornecedorResponse])
def listar_ofertas(produto_id: int | None = None, fornecedor_id: int | None = None, db: Session = Depends(get_db)):
    consulta = db.query(models.OfertaFornecedor)
    if produto_id is not None:
        consulta = consulta.filter(models.OfertaFornecedor.produto_id == produto_id)
    if fornecedor_id is not None:
        consulta = consulta.filter(models.OfertaFornecedor.fornecedor_id == fornecedor_id)
    return consulta.order_by(models.OfertaFornecedor.preco_compra).all()


@app.put("/ofertas/{oferta_id}", response_model=schemas.OfertaFornecedorResponse)
def atualizar_oferta(oferta_id: int, dados: schemas.OfertaFornecedorUpdate, db: Session = Depends(get_db)):
    oferta = db.query(models.OfertaFornecedor).filter(models.OfertaFornecedor.id == oferta_id).first()
    if oferta is None:
        raise HTTPException(status_code=404, detail="Oferta não encontrada.")
    mudou = dados.preco_compra != oferta.preco_compra
    oferta.preco_compra = dados.preco_compra
    oferta.disponivel = dados.disponivel
    oferta.prazo_entrega_dias = dados.prazo_entrega_dias
    if mudou:
        db.add(models.HistoricoPrecoFornecedor(oferta_id=oferta.id, preco_compra=dados.preco_compra))
    db.commit()
    db.refresh(oferta)
    return oferta


@app.get("/ofertas/{oferta_id}/historico", response_model=list[schemas.HistoricoPrecoResponse])
def historico_precos(oferta_id: int, db: Session = Depends(get_db)):
    oferta = db.query(models.OfertaFornecedor).filter(models.OfertaFornecedor.id == oferta_id).first()
    if oferta is None:
        raise HTTPException(status_code=404, detail="Oferta não encontrada.")
    return db.query(models.HistoricoPrecoFornecedor).filter(
        models.HistoricoPrecoFornecedor.oferta_id == oferta_id
    ).order_by(models.HistoricoPrecoFornecedor.registrado_em).all()


@app.post("/precificacao/simular", response_model=schemas.PrecificacaoResponse)
def simular_precificacao(dados: schemas.PrecificacaoRequest):
    from app.services.pricing import calcular_precificacao
    try:
        return calcular_precificacao(dados)
    except ValueError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


@app.get("/mercadolivre/buscar")
def buscar_anuncios_mercado_livre(
    q: str = Query(..., min_length=2, max_length=100),
    limite: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    from app.integrations.mercadolivre import buscar_anuncios, MercadoLivreAPIError
    try:
        token = get_access_token(db)
        return buscar_anuncios(q, limite, access_token=token)
    except OAuthConfigurationError as erro:
        raise HTTPException(status_code=503, detail=str(erro))
    except (OAuthExchangeError, MercadoLivreAPIError) as erro:
        raise HTTPException(status_code=502, detail=str(erro))
    except ValueError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


@app.get("/oauth/start", include_in_schema=False)
def iniciar_oauth(db: Session = Depends(get_db)):
    try:
        url, state = create_authorization_url(db)
        response = RedirectResponse(url, status_code=302)
        response.set_cookie(
            "ml_oauth_state", state, max_age=600, httponly=True,
            secure=True, samesite="lax", path="/oauth/callback",
        )
        return response
    except OAuthConfigurationError as erro:
        return HTMLResponse(oauth_result_page("Autorização ainda não configurada", str(erro)), status_code=503)


@app.get("/oauth/callback", response_class=HTMLResponse, include_in_schema=False)
def receber_callback(request: Request, code: str | None = None, state: str | None = None,
                     error: str | None = None, db: Session = Depends(get_db)):
    if error:
        response = HTMLResponse(oauth_result_page("Autorização não concluída", "O Mercado Livre não concluiu a autorização."))
        response.status_code = 400
        response.delete_cookie("ml_oauth_state", path="/oauth/callback")
        return response
    cookie_state = request.cookies.get("ml_oauth_state")
    if not state or not code or not cookie_state or not secrets.compare_digest(state, cookie_state):
        response = HTMLResponse(oauth_result_page("Resposta inválida", "Não foi possível validar o retorno. Inicie uma nova autorização."))
        response.status_code = 400
        response.delete_cookie("ml_oauth_state", path="/oauth/callback")
        return response
    if not consume_authorization_state(db, state):
        response = HTMLResponse(oauth_result_page("Solicitação expirada", "Inicie uma nova autorização pelo SmartSeller AI."))
        response.status_code = 400
        response.delete_cookie("ml_oauth_state", path="/oauth/callback")
        return response
    try:
        exchange_authorization_code(db, code)
    except (OAuthConfigurationError, OAuthExchangeError) as erro:
        response = HTMLResponse(oauth_result_page("Não foi possível conectar a conta", str(erro)))
        response.status_code = 502
        response.delete_cookie("ml_oauth_state", path="/oauth/callback")
        return response
    response = HTMLResponse(oauth_result_page("Conta conectada", "A autorização foi concluída e as credenciais foram armazenadas criptografadas."))
    response.delete_cookie("ml_oauth_state", path="/oauth/callback")
    return response


@app.delete("/oauth/accounts/{account_id}", include_in_schema=False)
def desconectar_conta(account_id: str, db: Session = Depends(get_db)):
    if not disconnect_account(db, account_id):
        raise HTTPException(status_code=404, detail="Conta não encontrada.")
    return {"status": "disconnected"}
