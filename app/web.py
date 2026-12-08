from html import escape

LANDING_PAGE = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="SmartSeller AI: análise de anúncios, fornecedores e rentabilidade para revenda no Mercado Livre.">
<title>SmartSeller AI | Decisões de revenda com dados</title>
<style>
:root{color-scheme:dark;--bg:#0b1020;--line:#26334d;--muted:#aab6cc;--text:#f5f7fb;--accent:#8b9cff;--green:#65e0bd}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 80% 0%,#1b2b4d 0,transparent 45%),var(--bg);color:var(--text);font:16px/1.6 system-ui,sans-serif}a{color:inherit}
.wrap{max-width:1080px;margin:auto;padding:28px 24px 72px}.nav{display:flex;justify-content:space-between;padding:8px 0 64px}.brand{font-weight:800;font-size:20px}.brand span{color:var(--green)}.nav a{color:var(--muted);text-decoration:none}
.hero{max-width:760px;padding:24px 0 56px}.eyebrow{color:var(--green);font-size:13px;font-weight:700;letter-spacing:.14em;text-transform:uppercase}.hero h1{font-size:clamp(38px,7vw,68px);line-height:1.04;letter-spacing:-.055em;margin:18px 0}.hero p{font-size:19px;color:var(--muted)}.actions{display:flex;gap:12px;flex-wrap:wrap;margin-top:28px}.btn{display:inline-block;padding:12px 18px;border-radius:12px;text-decoration:none;font-weight:700;background:var(--accent);color:#0b1020}.btn.secondary{background:transparent;color:var(--text);border:1px solid var(--line)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin:20px 0 54px}.card{background:#121a2e;border:1px solid var(--line);border-radius:18px;padding:22px}.card h2{font-size:18px}.card p,.muted{color:var(--muted);font-size:14px}.note{border-left:3px solid var(--green);padding:14px 18px;background:#101b2b;color:var(--muted)}footer{border-top:1px solid var(--line);padding-top:22px;margin-top:54px;color:var(--muted);font-size:13px}
</style></head><body><main class="wrap">
<nav class="nav"><div class="brand">SmartSeller<span> AI</span></div><a href="/docs">Documentação da API ↗</a></nav>
<section class="hero"><div class="eyebrow">Análise inteligente para revenda</div><h1>Encontre oportunidades. Faça as contas antes de comprar.</h1>
<p>O SmartSeller AI reúne informações de anúncios, ofertas de fornecedores e custos para ajudar a avaliar oportunidades de revenda no Mercado Livre com mais clareza.</p>
<div class="actions"><a class="btn" href="/docs">Conhecer a API</a><a class="btn secondary" href="/health">Verificar disponibilidade</a></div></section>
<section class="grid">
<article class="card"><h2>Pesquisa de anúncios</h2><p>Estrutura de consulta para observar preços e características de anúncios do Mercado Livre.</p></article>
<article class="card"><h2>Fornecedores e ofertas</h2><p>Cadastre fornecedores, relacione ofertas aos produtos e acompanhe alterações de preço de compra.</p></article>
<article class="card"><h2>Simulação de rentabilidade</h2><p>Estime custos, taxas, lucro, margem e preço de equilíbrio antes de tomar uma decisão.</p></article>
</section>
<h2>Uma ferramenta de apoio à decisão</h2><p class="muted">Os resultados são estimativas baseadas nos dados informados e nas informações disponíveis nas consultas. Estoque anunciado não comprova vendas nem demanda. O SmartSeller AI não realiza compras, não publica anúncios e não altera contas do Mercado Livre.</p>
<div class="note">Projeto em desenvolvimento. A integração oficial com o Mercado Livre depende da aprovação e configuração da aplicação no portal de desenvolvedores.</div>
<footer>© 2026 SmartSeller AI · Projeto em desenvolvimento · <a href="/docs">API</a> · <a href="/health">Status</a></footer>
</main></body></html>"""

def oauth_result_page(title: str, message: str):
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} | SmartSeller AI</title><style>body{{margin:0;background:#0b1020;color:#f5f7fb;font:16px/1.6 system-ui,sans-serif;display:grid;place-items:center;min-height:100vh;padding:24px}}main{{max-width:620px;background:#121a2e;border:1px solid #26334d;border-radius:18px;padding:32px}}p{{color:#aab6cc}}a{{color:#8b9cff}}</style></head><body><main><small>SmartSeller AI · OAuth</small><h1>{escape(title)}</h1><p>{escape(message)}</p><a href="/">Voltar à página inicial</a></main></body></html>"""
