import hashlib
import hmac
import os
import secrets
import time
from urllib.parse import urlencode

from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import engine, Base, get_db
from app import models, schemas
from app.web import LANDING_PAGE, oauth_result_page

# Criar as tabelas do banco de dados
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartSeller AI",
    description="Sistema inteligente de anÃ¡lise de oportunidades no Mercado Livre.",
    version="0.2.0"
)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return LANDING_PAGE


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
                            detail="JÃ¡ existe um produto cadastrado com este cÃ³digo.")
    return novo_produto


@app.get("/produtos", response_model=list[schemas.ProdutoResponse])
def listar_produtos(db: Session = Depends(get_db)):
    return db.query(models.Produto).all()


@app.get("/produtos/{produto_id}", response_model=schemas.ProdutoResponse)
def consultar_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto nÃ£o encontrado.")
    return produto


@app.delete("/produtos/{produto_id}")
def excluir_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto nÃ£o encontrado.")
    db.delete(produto)
    db.commit()
    return {"mensagem": "Produto excluÃ­do com sucesso."}


@app.put("/produtos/{produto_id}", response_model=schemas.ProdutoResponse)
def atualizar_produto(produto_id: int, dados: schemas.ProdutoCreate,
                      db: Session = Depends(get_db)):
    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    if produto is None:
        raise HTTPException(status_code=404, detail="Produto nÃ£o encontrado.")
    for campo, valor in dados.model_dump().items():
        setattr(produto, campo, valor)
    try:
        db.commit()
        db.refresh(produto)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,
                            detail="JÃ¡ existe outro produto cadastrado com este cÃ³digo.")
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
        raise HTTPException(status_code=404, detail="Fornecedor nÃ£o encontrado.")
    return fornecedor


@app.put("/fornecedores/{fornecedor_id}", response_model=schemas.FornecedorResponse)
def atualizar_fornecedor(fornecedor_id: int, dados: schemas.FornecedorCreate,
                         db: Session = Depends(get_db)):
    fornecedor = db.query(models.Fornecedor).filter(
        models.Fornecedor.id == fornecedor_id
    ).first()
    if fornecedor is None:
        raise HTTPException(status_code=404, detail="Fornecedor nÃ£o encontrado.")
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
        raise HTTPException(status_code=404, detail="Fornecedor nÃ£o encontrado.")
    db.delete(fornecedor)
    db.commit()
    return {"mensagem": "Fornecedor excluÃ­do com sucesso."}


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
        raise HTTPException(status_code=404, detail="Produto nÃ£o encontrado.")
    if fornecedor is None:
        raise HTTPException(status_code=404, detail="Fornecedor nÃ£o encontrado.")
    oferta_existente = db.query(models.OfertaFornecedor).filter(
        models.OfertaFornecedor.produto_id == dados.produto_id,
        models.OfertaFornecedor.fornecedor_id == dados.fornecedor_id
    ).first()
    if oferta_existente:
        raise HTTPException(status_code=409,
                            detail="JÃ¡ existe uma oferta deste fornecedor para este produto.")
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
        raise HTTPException(status_code=404, detail="Oferta nÃ£o encontrada.")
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
        raise HTTPException(status_code=404, detail="Oferta nÃ£o encontrada.")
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


def _assinar_estado(timestamp: str, nonce: str, secret: str) -> str:
    mensagem = f"{timestamp}.{nonce}".encode("utf-8")
    return hmac.new(secret.encode("utf-8"), mensagem, hashlib.sha256).hexdigest()


def _criar_estado(secret: str) -> str:
    timestamp = str(int(time.time()))
    nonce = secrets.token_urlsafe(24)
    return f"{timestamp}.{nonce}.{_assinar_estado(timestamp, nonce, secret)}"


def _validar_estado(state: str, secret: str, validade_segundos: int = 600) -> bool:
    try:
        timestamp, nonce, assinatura = state.split(".", 2)
        idade = int(time.time()) - int(timestamp)
        if idade < 0 or idade > validade_segundos or not nonce:
            return False
        esperada = _assinar_estado(timestamp, nonce, secret)
        return hmac.compare_digest(assinatura, esperada)
    except (ValueError, TypeError):
        return False


@app.get("/oauth/start", include_in_schema=False)
def iniciar_oauth():
    client_id = os.getenv("ML_CLIENT_ID", "").strip()
    redirect_uri = os.getenv("ML_REDIRECT_URI", "").strip()
    state_secret = os.getenv("OAUTH_STATE_SECRET", "").strip()
    if not client_id or not redirect_uri or not state_secret:
        return HTMLResponse(oauth_result_page(
            "Autorização ainda não configurada",
            "A estrutura OAuth está publicada, mas o início da autorização será habilitado depois que o aplicativo for liberado no DevCenter e suas configurações forem adicionadas com segurança."
        ), status_code=503)
    state = _criar_estado(state_secret)
    parametros = urlencode({
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "state": state
    })
    return RedirectResponse(
        f"https://auth.mercadolivre.com.br/authorization?{parametros}",
        status_code=302
    )


@app.get("/oauth/callback", response_class=HTMLResponse, include_in_schema=False)
def receber_callback(
    code: str | None = None,
    state: str | None = None,
    error: str | None = None
):
    if error:
        return HTMLResponse(oauth_result_page(
            "Autorização não concluída",
            "O Mercado Livre não concluiu a autorização. Verifique as configurações do aplicativo e tente novamente."
        ), status_code=400)

    state_secret = os.getenv("OAUTH_STATE_SECRET", "").strip()
    if not state_secret:
        return HTMLResponse(oauth_result_page(
            "Configuração pendente",
            "O retorno OAuth foi alcançado, mas a validação de segurança ainda não está configurada no servidor."
        ), status_code=503)

    if not state or not _validar_estado(state, state_secret):
        return HTMLResponse(oauth_result_page(
            "Não foi possível validar a autorização",
            "O parâmetro de segurança não foi reconhecido ou expirou. Inicie uma nova tentativa pelo endereço oficial do aplicativo."
        ), status_code=400)

    if not code:
        return HTMLResponse(oauth_result_page(
            "Código de autorização ausente",
            "O Mercado Livre retornou sem um código de autorização. Nenhuma credencial foi armazenada."
        ), status_code=400)

    return HTMLResponse(oauth_result_page(
        "Retorno de autorização recebido",
        "O SmartSeller AI recebeu a resposta do Mercado Livre e validou o estado de segurança. A troca do código por tokens será ativada após configurar as credenciais do aplicativo e o armazenamento seguro e persistente."
    ))
