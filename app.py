import os
import re
import json
import sqlite3
import threading
import requests
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template_string, jsonify, request, session, redirect, url_for, abort
from templates import PUBLIC_HTML, PRODUCT_DETAIL_HTML, LOGIN_HTML, ADMIN_HTML

app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY", "faroglobal-secret-key-2026")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@2026!")
CRON_SECRET_KEY = os.environ.get("CRON_SECRET_KEY", "radar2026")
SERPER_API_KEY = os.environ.get("SERPER_API_KEY", "")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

DB_PATH = "faroglobal_catalog_v2.db"

FAILED_LOGINS = {}
MAX_ATTEMPTS = 5
BLOCK_MINUTES = 30

def is_ip_blocked(ip):
    record = FAILED_LOGINS.get(ip)
    if not record:
        return False
    attempts, blocked_until = record
    if blocked_until and datetime.now() < blocked_until:
        return True
    if blocked_until and datetime.now() >= blocked_until:
        del FAILED_LOGINS[ip]
    return False

def register_failed_login(ip):
    attempts, _ = FAILED_LOGINS.get(ip, (0, None))
    attempts += 1
    blocked_until = datetime.now() + timedelta(minutes=BLOCK_MINUTES) if attempts >= MAX_ATTEMPTS else None
    FAILED_LOGINS[ip] = (attempts, blocked_until)

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_url TEXT UNIQUE,
            title TEXT,
            continent TEXT,
            region TEXT,
            format_type TEXT,
            offer_tag TEXT,
            summary TEXT,
            features_json TEXT,
            target_audience TEXT,
            platform_name TEXT,
            guarantee TEXT,
            social_proof TEXT,
            image_url TEXT,
            is_featured INTEGER DEFAULT 0,
            status TEXT DEFAULT 'draft',
            affiliate_url TEXT,
            created_at TEXT,
            demand_score INTEGER DEFAULT 85,
            price_label TEXT DEFAULT 'Consultar Oferta'
        )
    ''')
    for col_sql in [
        "ALTER TABLE products ADD COLUMN demand_score INTEGER DEFAULT 85",
        "ALTER TABLE products ADD COLUMN price_label TEXT DEFAULT 'Consultar Oferta'"
    ]:
        try:
            c.execute(col_sql)
        except sqlite3.OperationalError:
            pass
    conn.commit()

    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        seed_items = [
            (
                "https://n8n.io/workflows/",
                "Automação de Fluxos com Agentes de IA (n8n)",
                "Estados Unidos", "Estados Unidos 🇺🇸", "Cursos & IA", "acesso_imediato",
                "Plataforma e fluxos prontos para automatizar atendimento, prospecção e vendas com agentes de IA sem precisar programar do zero.",
                json.dumps([
                    "Templates prontos de agentes de atendimento no WhatsApp e e-mail",
                    "Integração direta com OpenAI, Gemini, Google Sheets e CRMs",
                    "Fluxos replicáveis com 1 clique para agências e negócios",
                    "Atualizações contínuas da comunidade oficial"
                ], ensure_ascii=False),
                "Empreendedores digitais, gestores de tráfego, agências e profissionais que buscam escala.",
                "n8n Official", "Acesso Gratuito + Planos Cloud", "★ 4.9 • Top Validado • 100% Online",
                "https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=800&q=80",
                1, "published", "https://n8n.io/workflows/", now_str, 98, "Plano Grátis / Cloud"
            ),
            (
                "https://www.notion.so/templates/category/second-brain",
                "Sistema Segundo Cérebro no Notion (Gestão Total)",
                "Europa", "Europa (Reino Unido) 🇬🇧", "Templates & Planilhas", "ticket_baixo",
                "Template completo de gestão de projetos, finanças pessoais, hábitos e metas pronto para duplicar na sua conta Notion com 1 clique.",
                json.dumps([
                    "Painel centralizado de tarefas, projetos e calendário semanal",
                    "Controle financeiro integrado com metas mensais",
                    "Área de estudos, leitura e organização de ideias",
                    "Compatível com conta gratuita do Notion no celular e PC"
                ], ensure_ascii=False),
                "Estudantes, freelancers, criadores de conteúdo e gestores que querem organizar toda a rotina.",
                "Notion Marketplace", "Acesso Vitalício após duplicação", "★ 4.9 • Mais Baixado • Modelo Notion",
                "https://images.unsplash.com/photo-1484480974693-6ca0a78fb36b?auto=format&fit=crop&w=800&q=80",
                1, "published", "https://www.notion.so/templates/category/second-brain", now_str, 96, "A partir de US$ 19"
            ),
            (
                "https://www.heygen.com/",
                "HeyGen: Estúdio de Vídeos e Dublagem com Avatares de IA",
                "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia",
                "Ferramenta web que cria vídeos com avatares realistas e traduz/dubla gravações com sincronia labial perfeita em dezenas de idiomas.",
                json.dumps([
                    "Clonagem de voz e tradução de vídeos mantendo o tom original",
                    "Biblioteca com dezenas de avatares ultra-realistas prontos",
                    "Exportação em alta definição direto pelo navegador",
                    "Ideal para vídeos de vendas, treinamentos e redes sociais"
                ], ensure_ascii=False),
                "Criadores de conteúdo, infoprodutores, professores e equipes de marketing.",
                "Plataforma Web Oficial", "Teste Grátis Disponível", "★ 4.9 • Líder Global IA • 100% Online",
                "https://images.unsplash.com/photo-1633356122544-f134324a6cee?auto=format&fit=crop&w=800&q=80",
                1, "published", "https://www.heygen.com/", now_str, 95, "Teste Grátis"
            )
        ]
        c.executemany('''
            INSERT OR IGNORE INTO products (
                source_url, title, continent, region, format_type, offer_tag, summary,
                features_json, target_audience, platform_name, guarantee, social_proof,
                image_url, is_featured, status, affiliate_url, created_at, demand_score, price_label
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', seed_items)
        conn.commit()
    conn.close()

init_db()

DEFAULT_IMAGES = {
    "Cursos & IA": "https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=800&q=80",
    "Templates & Planilhas": "https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=800&q=80",
    "Ferramentas & Micro-SaaS": "https://images.unsplash.com/photo-1633356122544-f134324a6cee?auto=format&fit=crop&w=800&q=80",
    "E-books & Guias Práticos": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=800&q=80"
}

def extract_og_image(url, fallback_img):
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
            timeout=6
        )
        if resp.status_code == 200:
            match = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']', resp.text, re.IGNORECASE)
            if not match:
                match = re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']', resp.text, re.IGNORECASE)
            if match:
                img = match.group(1).strip()
                if img.startswith("http"):
                    return img
    except Exception:
        pass
    return fallback_img

def detect_price_fallback(text):
    match = re.search(r'(R\$\s?\d{1,3}(?:\.\d{3})*(?:,\d{2})?|US\$\s?\d+(?:\.\d{2})?)', text, re.IGNORECASE)
    return match.group(1) if match else "Consultar Oferta"

NICHE_QUERIES = {
    "geral": [
        ('site:hotmart.com/pt-br/marketplace/produtos "R$" ("curso" OR "planilha")', "Brasil", "Brasil 🇧🇷", "Hotmart Marketplace"),
        ('site:pay.kiwify.com.br ("R$" OR "garantia")', "Brasil", "Brasil 🇧🇷", "Kiwify Checkout"),
        ('site:sun.eduzz.com OR site:chk.eduzz.com ("R$" OR "garantia")', "Brasil", "Brasil 🇧🇷", "Eduzz Checkout"),
        ('site:producthunt.com/products "AI"', "Estados Unidos", "Estados Unidos 🇺🇸", "Product Hunt US")
    ],
    "brasil": [
        ('site:hotmart.com/pt-br/marketplace/produtos "planilha" "R$"', "Brasil", "Brasil 🇧🇷", "Hotmart Planilhas"),
        ('site:hotmart.com/pt-br/marketplace/produtos ("inteligência artificial" OR "marketing") "R$"', "Brasil", "Brasil 🇧🇷", "Hotmart Cursos"),
        ('site:pay.kiwify.com.br ("planilha" OR "método")', "Brasil", "Brasil 🇧🇷", "Kiwify BR")
    ],
    "ia": [
        ('site:hotmart.com/pt-br/marketplace/produtos ("inteligência artificial" OR "chatgpt")', "Brasil", "Brasil 🇧🇷", "Hotmart IA"),
        ('site:producthunt.com/products "AI agent" OR "AI tool"', "Estados Unidos", "Estados Unidos 🇺🇸", "Product Hunt US")
    ],
    "planilhas": [
        ('site:hotmart.com/pt-br/marketplace/produtos ("planilha" OR "excel")', "Brasil", "Brasil 🇧🇷", "Hotmart Planilhas"),
        ('site:notion.so/templates "finance" OR "dashboard"', "Europa", "Europa (Reino Unido) 🇬🇧", "Notion Marketplace")
    ],
    "saas": [
        ('site:producthunt.com/products "SaaS"', "Estados Unidos", "Estados Unidos 🇺🇸", "Product Hunt US")
    ]
}

def structure_and_score_with_gemini(raw_title, raw_snippet, url, platform_name):
    fallback_price = detect_price_fallback(f"{raw_title} {raw_snippet}")
    if not GEMINI_API_KEY:
        has_proof = any(k in raw_snippet.lower() for k in ["4.8", "4.9", "5.0", "avaliações", "alunos", "mais vendido", "garantia"])
        score = 88 if has_proof else 75
        return {
            "title": raw_title[:85],
            "format_type": "Cursos & IA",
            "offer_tag": "acesso_imediato",
            "price_label": fallback_price,
            "summary": raw_snippet or f"Produto digital disponível via {platform_name} com acesso online imediato.",
            "features": [
                "Acesso 100% digital e imediato após confirmação",
                "Material estruturado para aplicação prática",
                "Suporte direto na plataforma oficial",
                "Garantia conforme política do produtor"
            ],
            "target_audience": "Pessoas e profissionais que buscam resultados práticos neste tema.",
            "guarantee": "7 dias de garantia incondicional",
            "demand_score": score
        }

    prompt = f"""
    Você é um analista de mercado e curador de produtos digitais para o portal Faro Global.
    Analise este produto encontrado na web, extraia o preço se estiver visível, avalie os sinais de demanda e monte uma ficha técnica limpa em Português do Brasil.

    Título bruto: {raw_title}
    Trecho/Snippet da página: {raw_snippet}
    URL: {url}
    Plataforma: {platform_name}

    Critérios para o campo "demand_score" (inteiro de 0 a 100):
    - Dê 80 a 99 se for um curso, planilha, e-book ou ferramenta digital específica e vendável.
    - Dê 40 a 60 apenas se for uma página de erro 404, login genérico ou termo de uso sem produto.

    Responda APENAS com um JSON válido neste formato exato:
    {{
      "title": "Nome comercial claro e atrativo do produto (sem lixo de URL ou nome da plataforma)",
      "format_type": "Escolha EXATAMENTE um entre: Cursos & IA | Templates & Planilhas | Ferramentas & Micro-SaaS | E-books & Guias Práticos",
      "offer_tag": "Escolha EXATAMENTE um entre: ticket_baixo | acesso_imediato | recorrencia",
      "price_label": "Extraia o preço encontrado no texto (ex: R$ 47,00 ou 12x de R$ 19,90 ou Teste Grátis). Se não houver número de preço no texto, escreva exatamente: Consultar Oferta",
      "summary": "Resumo objetivo de 2 a 3 linhas explicando o que é o produto e qual problema resolve.",
      "features": [
        "Entregável ou benefício prático 1",
        "Entregável ou benefício prático 2",
        "Entregável ou benefício prático 3",
        "Entregável ou benefício prático 4"
      ],
      "target_audience": "Para quem este produto é ideal (1 frase clara).",
      "guarantee": "7 dias de garantia (ou Teste Grátis se for SaaS)",
      "demand_score": 88
    }}
    """
    try:
        resp = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}",
            headers={"Content-Type": "application/json"},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"}
            },
            timeout=15
        )
        if resp.status_code == 200:
            text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)
    except Exception:
        pass
    return {
        "title": raw_title[:85],
        "format_type": "Cursos & IA",
        "offer_tag": "acesso_imediato",
        "price_label": fallback_price,
        "summary": raw_snippet or f"Produto digital disponível via {platform_name}.",
        "features": [
            "Acesso 100% digital e imediato",
            "Material prático e estruturado",
            "Garantia oficial da plataforma"
        ],
        "target_audience": "Público interessado no tema.",
        "guarantee": "7 dias de garantia",
        "demand_score": 80
    }

def run_catalog_scanner(nicho="geral"):
    if not SERPER_API_KEY:
        return
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    queries = NICHE_QUERIES.get(nicho, NICHE_QUERIES["geral"])

    for query, continent, region, platform_name in queries:
        try:
            resp = requests.post(
                "https://google.serper.dev/search",
                headers={"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"},
                json={"q": query, "gl": "br", "hl": "pt-br", "num": 5},
                timeout=12
            )
            if resp.status_code != 200:
                continue
            results = resp.json().get("organic", [])
            for item in results:
                link = item.get("link", "").strip()
                raw_title = item.get("title", "").strip()
                raw_snippet = item.get("snippet", "").strip()
                if not link or not raw_title:
                    continue

                c.execute("SELECT id FROM products WHERE source_url = ?", (link,))
                if c.fetchone():
                    continue

                structured = structure_and_score_with_gemini(raw_title, raw_snippet, link, platform_name)
                if not structured:
                    continue

                score = int(structured.get("demand_score", 80))
                if score < 65:
                    continue

                fmt = structured.get("format_type", "Cursos & IA")
                if fmt not in DEFAULT_IMAGES:
                    fmt = "Cursos & IA"

                fallback_img = DEFAULT_IMAGES.get(fmt)
                product_img = item.get("imageUrl") or extract_og_image(link, fallback_img)
                price_label = structured.get("price_label", "Consultar Oferta")

                c.execute('''
                    INSERT OR IGNORE INTO products (
                        source_url, title, continent, region, format_type, offer_tag, summary,
                        features_json, target_audience, platform_name, guarantee, social_proof,
                        image_url, is_featured, status, affiliate_url, created_at, demand_score, price_label
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    link,
                    structured.get("title", raw_title),
                    continent,
                    region,
                    fmt,
                    structured.get("offer_tag", "acesso_imediato"),
                    structured.get("summary", raw_snippet),
                    json.dumps(structured.get("features", []), ensure_ascii=False),
                    structured.get("target_audience", "Público interessado no tema."),
                    f"{platform_name} (Score {score}/100)",
                    structured.get("guarantee", "7 dias de garantia"),
                    f"★ Top Demanda ({score}/100) • {platform_name}",
                    product_img,
                    0,
                    "draft",
                    link,
                    datetime.now().strftime("%d/%m/%Y %H:%M"),
                    score,
                    price_label
                ))
                conn.commit()
        except Exception:
            continue
    conn.close()

@app.route("/")
def index():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM products WHERE status = 'published' AND is_featured = 1 ORDER BY demand_score DESC, id DESC LIMIT 3")
    featured_items = c.fetchall()
    c.execute("SELECT * FROM products WHERE status = 'published' AND is_featured = 0 ORDER BY demand_score DESC, id DESC")
    items = c.fetchall()
    conn.close()
    return render_template_string(PUBLIC_HTML, featured_items=featured_items, items=items)

@app.route("/produto/<int:item_id>")
def product_detail(item_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM products WHERE id = ? AND status = 'published'", (item_id,))
    item = c.fetchone()
    conn.close()
    if not item:
        abort(404)
    try:
        features = json.loads(item[8]) if item[8] else []
    except Exception:
        features = []
    return render_template_string(PRODUCT_DETAIL_HTML, item=item, features=features)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    if is_ip_blocked(ip):
        return render_template_string(LOGIN_HTML, error="Muitas tentativas falhas. Tente novamente em 30 minutos."), 429
    if request.method == "POST":
        if request.form.get("password", "") == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin_panel"))
        register_failed_login(ip)
        return render_template_string(LOGIN_HTML, error="Senha incorreta."), 401
    return render_template_string(LOGIN_HTML, error=None)

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/admin")
@login_required
def admin_panel():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM products WHERE status = 'draft' ORDER BY demand_score DESC, id DESC")
    draft_items = c.fetchall()
    c.execute("SELECT * FROM products WHERE status = 'published' ORDER BY is_featured DESC, demand_score DESC, id DESC")
    published_items = c.fetchall()
    conn.close()
    return render_template_string(
        ADMIN_HTML,
        draft_items=draft_items,
        published_items=published_items,
        has_serper=bool(SERPER_API_KEY),
        has_gemini=bool(GEMINI_API_KEY),
        msg=request.args.get("msg")
    )

@app.route("/admin/scan", methods=["POST"])
@login_required
def admin_scan():
    if not SERPER_API_KEY:
        return redirect(url_for("admin_panel", msg="⚠️ Configure a variável SERPER_API_KEY no Render para ativar a busca automática."))
    nicho = request.form.get("nicho", "geral")
    threading.Thread(target=run_catalog_scanner, args=(nicho,), daemon=True).start()
    return redirect(url_for("admin_panel", msg=f"Varredura '{nicho.upper()}' iniciada! Aguarde 15 segundos e atualize a página (F5)."))

@app.route("/admin/approve/<int:item_id>", methods=["POST"])
@login_required
def admin_approve(item_id):
    title = request.form.get("title", "").strip()
    affiliate_url = request.form.get("affiliate_url", "").strip()
    image_url = request.form.get("image_url", "").strip()
    price_label = request.form.get("price_label", "").strip() or "Consultar Oferta"
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if image_url:
        c.execute(
            "UPDATE products SET title = ?, affiliate_url = ?, image_url = ?, price_label = ?, status = 'published' WHERE id = ?",
            (title, affiliate_url, image_url, price_label, item_id)
        )
    else:
        c.execute(
            "UPDATE products SET title = ?, affiliate_url = ?, price_label = ?, status = 'published' WHERE id = ?",
            (title, affiliate_url, price_label, item_id)
        )
    conn.commit()
    conn.close()
    return redirect(url_for("admin_panel", msg="Produto aprovado e publicado na vitrine com valor, foto e página exclusiva!"))

@app.route("/admin/add", methods=["POST"])
@login_required
def admin_add():
    title = request.form.get("title", "").strip()
    source_url = request.form.get("affiliate_url", "").strip()
    continent = request.form.get("continent", "Brasil")
    region = request.form.get("region", "Brasil 🇧🇷")
    format_type = request.form.get("format_type", "Cursos & IA")
    offer_tag = request.form.get("offer_tag", "ticket_baixo")
    price_label = request.form.get("price_label", "").strip() or "Consultar Oferta"
    guarantee = request.form.get("guarantee", "7 dias de garantia").strip()
    social_proof = request.form.get("social_proof", "★ 4.9 • 100% Digital • Entrega Imediata").strip()
    image_url = request.form.get("image_url", "").strip() or DEFAULT_IMAGES.get(format_type)
    is_featured = 1 if request.form.get("is_featured") == "1" else 0
    summary = request.form.get("summary", "").strip()
    target_audience = request.form.get("target_audience", "Público interessado em soluções digitais práticas.").strip()
    raw_features = request.form.get("features", "").strip()
    features_list = [line.strip() for line in raw_features.splitlines() if line.strip()] or [
        "Acesso 100% online e imediato",
        "Material prático pronto para aplicar",
        "Suporte oficial na plataforma"
    ]

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('''
            INSERT INTO products (
                source_url, title, continent, region, format_type, offer_tag, summary,
                features_json, target_audience, platform_name, guarantee, social_proof,
                image_url, is_featured, status, affiliate_url, created_at, demand_score, price_label
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            f"{source_url}#{int(datetime.now().timestamp())}",
            title, continent, region, format_type, offer_tag, summary,
            json.dumps(features_list, ensure_ascii=False),
            target_audience, "Curadoria Oficial", guarantee, social_proof,
            image_url, is_featured, "published", source_url, datetime.now().strftime("%d/%m/%Y %H:%M"), 95, price_label
        ))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return redirect(url_for("admin_panel", msg="Erro: Este produto já está cadastrado."))
    conn.close()
    return redirect(url_for("admin_panel", msg="Produto publicado na vitrine com página completa!"))

@app.route("/admin/update/<int:item_id>", methods=["POST"])
@login_required
def admin_update(item_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    image_url = request.form.get("image_url", "").strip()
    price_label = request.form.get("price_label", "").strip() or "Consultar Oferta"
    if image_url:
        c.execute(
            "UPDATE products SET price_label = ?, guarantee = ?, affiliate_url = ?, image_url = ? WHERE id = ?",
            (price_label, request.form.get("guarantee", "").strip(), request.form.get("affiliate_url", "").strip(), image_url, item_id)
        )
    else:
        c.execute(
            "UPDATE products SET price_label = ?, guarantee = ?, affiliate_url = ? WHERE id = ?",
            (price_label, request.form.get("guarantee", "").strip(), request.form.get("affiliate_url", "").strip(), item_id)
        )
    conn.commit()
    conn.close()
    return redirect(url_for("admin_panel", msg="Valor, foto e link do produto atualizados!"))

@app.route("/admin/toggle_featured/<int:item_id>", methods=["POST"])
@login_required
def admin_toggle_featured(item_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE products SET is_featured = CASE WHEN is_featured = 1 THEN 0 ELSE 1 END WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin_panel", msg="Destaque atualizado!"))

@app.route("/admin/delete/<int:item_id>", methods=["POST"])
@login_required
def admin_delete(item_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM products WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin_panel", msg="Produto removido."))

@app.route("/ping")
def ping():
    return "OK", 200

@app.route("/scan")
@app.route("/cron/radar")
def cron_radar():
    key = request.args.get("key", "")
    nicho = request.args.get("nicho", "geral")
    if key != CRON_SECRET_KEY:
        return jsonify({"status": "unauthorized"}), 403
    threading.Thread(target=run_catalog_scanner, args=(nicho,), daemon=True).start()
    return jsonify({"status": "started", "nicho": nicho, "mode": "bestsellers_drafts_v2"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
