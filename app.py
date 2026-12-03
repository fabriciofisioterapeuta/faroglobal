import os
import time
import sqlite3
import threading
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from functools import wraps
from deep_translator import GoogleTranslator
from flask import Flask, render_template_string, jsonify, request, session, redirect, url_for
from templates import PUBLIC_HTML, LOGIN_HTML, ADMIN_HTML

app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY", "faroglobal-secret-key-2026")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@2026!")
CRON_SECRET_KEY = os.environ.get("CRON_SECRET_KEY", "radar2026")
DB_PATH = "faroglobal_digital_v10.db"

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
        CREATE TABLE IF NOT EXISTS opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            term_origin TEXT UNIQUE,
            term_br TEXT,
            continent TEXT,
            region TEXT,
            format_type TEXT,
            offer_tag TEXT,
            description TEXT,
            why_trending TEXT,
            target_audience TEXT,
            source_name TEXT,
            price_prefix TEXT,
            price_value TEXT,
            social_proof TEXT,
            image_url TEXT,
            is_featured INTEGER DEFAULT 0,
            gap_score INTEGER,
            trend_source_url TEXT,
            br_market_url TEXT,
            supplier_url TEXT,
            affiliate_url TEXT,
            created_at TEXT
        )
    ''')
    conn.commit()

    c.execute("SELECT COUNT(*) FROM opportunities")
    if c.fetchone()[0] == 0:
        now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        seed_items = [
            # TOP 3 DESTAQUES COM LINKS DIRETOS PRECISOS
            ("n8n AI Workflow Automation", "Automação de Fluxos com Agentes de IA (n8n)", "Estados Unidos", "Estados Unidos 🇺🇸", "Cursos & IA", "acesso_imediato", "Plataforma e fluxos prontos para automatizar atendimento, prospecção e vendas com agentes de IA sem código.", "Explosão de buscas nos EUA por fluxos de automação empresarial.", "Empreendedores digitais, gestores de tráfego e agências.", "n8n Official Workflows", "Modalidade", "ACESSO VITALÍCIO", "★ 4.9 • Validado nos EUA • Entrega imediata", "https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=800&q=80", 1, 99, "https://trends.google.com/trends/explore?geo=US&q=n8n%20ai%20agent", "https://n8n.io/workflows/", "https://n8n.io/workflows/", "https://n8n.io/workflows/", now_str),
            ("Notion Second Brain System", "Sistema Segundo Cérebro no Notion (Gestão Total)", "Europa", "Europa (Reino Unido) 🇬🇧", "Templates & Planilhas", "ticket_baixo", "Template completo de gestão de projetos, finanças, hábitos e metas pessoais pronto para duplicar com 1 clique.", "Margem de 100%, custo zero de entrega e altíssima conversão.", "Estudantes universitários, freelancers, criadores e gestores.", "Notion Marketplace", "A partir de", "R$ 47", "★ 4.9 • Entrega imediata • Modelo Notion", "https://images.unsplash.com/photo-1484480974693-6ca0a78fb36b?auto=format&fit=crop&w=800&q=80", 1, 98, "https://trends.google.com/trends/explore?geo=GB&q=Notion%20Second%20Brain", "https://www.notion.so/templates/category/second-brain", "https://www.notion.so/templates/category/second-brain", "https://www.notion.so/templates/category/second-brain", now_str),
            ("HeyGen AI Video Dubbing Studio", "Ferramenta SaaS de Dublagem & Vídeos com Avatares de IA", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Plataforma web que traduz e dubla vídeos com sincronia labial perfeita em dezenas de idiomas em segundos.", "Forte adoção por criadores de conteúdo e canais dark.", "YouTubers, afiliados, social media e professores online.", "Product Hunt US", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Viral EUA • 100% Online", "https://images.unsplash.com/photo-1633356122544-f134324a6cee?auto=format&fit=crop&w=800&q=80", 1, 97, "https://www.producthunt.com/products/heygen", "https://www.heygen.com/", "https://www.heygen.com/", "https://www.heygen.com/", now_str),

            # BRASIL
            ("Automacao WhatsApp IA Hotmart", "Formação Prática de IA & Automação Comercial no WhatsApp", "Brasil", "Brasil 🇧🇷", "Cursos & IA", "acesso_imediato", "Treinamento passo a passo para montar atendentes virtuais no WhatsApp que qualificam leads e fecham vendas 24h.", "Demanda crescente em clínicas, escritórios e negócios locais.", "Donos de negócios locais, clínicas e gestores.", "Hotmart Marketplace BR", "Modalidade", "ACESSO IMEDIATO", "★ 4.9 • Hotmart • Passo a passo", "https://images.unsplash.com/photo-1611162617474-5b21e879e113?auto=format&fit=crop&w=800&q=80", 0, 96, "https://trends.google.com.br/trends/explore?geo=BR&q=Automacao%20WhatsApp%20IA", "https://hotmart.com/pt-br/marketplace", "https://hotmart.com/pt-br/marketplace", "https://hotmart.com/pt-br/marketplace", now_str),
            ("Planilha Controle Financeiro Google Sheets", "Planilha Automática de Finanças Pessoais & Investimentos", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Dashboard pronto em Excel e Google Sheets com gráficos automáticos para organizar orçamento, dívidas e metas.", "Ticket acessível e altíssima conversão mensal.", "Assalariados, autônomos, casais e investidores iniciantes.", "Hotmart Marketplace BR", "A partir de", "R$ 37", "★ 4.9 • Entrega imediata • Excel & Sheets", "https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&fit=crop&w=800&q=80", 0, 95, "https://trends.google.com.br/trends/explore?geo=BR&q=Planilha%20Controle%20Financeiro", "https://hotmart.com/pt-br/marketplace", "https://hotmart.com/pt-br/marketplace", "https://hotmart.com/pt-br/marketplace", now_str),
            ("Biblioteca Prompts ChatGPT Claude", "Biblioteca de 500 Prompts Profissionais para Negócios & Marketing", "Brasil", "Brasil 🇧🇷", "E-books & Guias Práticos", "ticket_baixo", "Coleção organizada de comandos prontos para copiar e colar na criação de anúncios, roteiros, e-mails e contratos.", "Compra por impulso de altíssima margem e utilidade imediata.", "Social media, copywriters, advogados, médicos e empreendedores.", "Kiwify Marketplace BR", "A partir de", "R$ 29", "★ 4.8 • Cópia imediata • Uso vitalício", "https://images.unsplash.com/photo-1620712943543-bcc4688e7485?auto=format&fit=crop&w=800&q=80", 0, 94, "https://trends.google.com.br/trends/explore?geo=BR&q=Prompts%20ChatGPT", "https://kiwify.com.br/", "https://kiwify.com.br/", "https://kiwify.com.br/", now_str),

            # ESTADOS UNIDOS
            ("ElevenLabs AI Voice & Audio SaaS", "Gerador de Voz Neural & Clonagem de Áudio Profissional com IA", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Plataforma líder mundial de narração realista com inteligência artificial para vídeos, cursos e atendimento.", "Ferramenta padrão para canais dark, dublagens e agentes de voz.", "Criadores de conteúdo, infoprodutores e agências.", "Product Hunt US", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Líder Global IA • 100% Web", "https://images.unsplash.com/photo-1589254065878-42c9da997008?auto=format&fit=crop&w=800&q=80", 0, 96, "https://www.producthunt.com/products/elevenlabs", "https://elevenlabs.io/", "https://elevenlabs.io/", "https://elevenlabs.io/", now_str),
            ("OpusClip AI Video Clipper SaaS", "Ferramenta de IA que Transforma Vídeos Longos em Cortes Virais", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Identifica automaticamente os melhores momentos de podcasts/aulas, adiciona legendas dinâmicas e exporta em 9:16.", "Ferramenta indispensável para Reels, TikTok e Shorts.", "Podcasters, criadores de conteúdo e social media.", "Product Hunt US", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Viral Criadores • 100% Web", "https://images.unsplash.com/photo-1536240478700-b869070f9279?auto=format&fit=crop&w=800&q=80", 0, 94, "https://www.producthunt.com/products/opus-clip", "https://www.opus.pro/", "https://www.opus.pro/", "https://www.opus.pro/", now_str),

            # EUROPA
            ("Gamma AI Presentation Builder", "Gerador de Slides e Apresentações Profissionais em Segundos", "Europa", "Europa (Alemanha) 🇩🇪", "Ferramentas & Micro-SaaS", "recorrencia", "Transforma tópicos ou documentos de texto em apresentações visuais prontas para exportar em PPTX ou PDF.", "Forte procura entre professores, palestrantes e consultores.", "Palestrantes, professores e consultores.", "Product Hunt EU/US", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Slides Rápidos • Exporta PPTX", "https://images.unsplash.com/photo-1557804506-669a67965ba0?auto=format&fit=crop&w=800&q=80", 0, 94, "https://www.producthunt.com/products/gamma", "https://gamma.app/", "https://gamma.app/", "https://gamma.app/", now_str),
            ("Notion Freelancer Operating System", "Painel Operacional Completo para Freelancers e Agências no Notion", "Europa", "Europa (Reino Unido) 🇬🇧", "Templates & Planilhas", "ticket_baixo", "Workspace pronto para gerenciar clientes, propostas, prazos, entregas e faturamento em um único link.", "Altíssima adoção entre trabalhadores remotos na Europa.", "Designers, editores de vídeo e gestores de tráfego.", "Notion Marketplace", "A partir de", "R$ 59", "★ 4.9 • Top UK • Duplicação em 1 clique", "https://images.unsplash.com/photo-1507925921958-8a62f3d1a50d?auto=format&fit=crop&w=800&q=80", 0, 94, "https://trends.google.com/trends/explore?geo=GB&q=Notion%20Freelancer%20Template", "https://www.notion.so/templates/category/freelance", "https://www.notion.so/templates/category/freelance", "https://www.notion.so/templates/category/freelance", now_str),

            # AMÉRICA DO SUL
            ("Sistema Gestion Clinicas Turnos AR", "Sistema Inteligente de Agendamento & Gestão de Clínicas", "América do Sul", "Argentina 🇦🇷", "Templates & Planilhas", "acesso_imediato", "Planilha/sistema automatizado de controle de pacientes, prontuário, agendas e faturamento recorrente.", "Forte adoção por clínicas e consultórios.", "Fisioterapeutas, dentistas e psicólogos.", "Google Trends AR", "A partir de", "R$ 67", "★ 4.9 • Top LATAM • Acesso imediato", "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?auto=format&fit=crop&w=800&q=80", 0, 95, "https://trends.google.com/trends/explore?geo=AR&q=gestion%20turnos%20clinicas", "https://hotmart.com/pt-br/marketplace", "https://hotmart.com/pt-br/marketplace", "https://hotmart.com/pt-br/marketplace", now_str)
        ]
        c.executemany('''
            INSERT OR IGNORE INTO opportunities (
                term_origin, term_br, continent, region, format_type, offer_tag, description,
                why_trending, target_audience, source_name, price_prefix, price_value, social_proof,
                image_url, is_featured, gap_score, trend_source_url, br_market_url, supplier_url, affiliate_url, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', seed_items)
        conn.commit()
    conn.close()

init_db()

DIGITAL_KEYWORDS = [
    "ai", "ia", "gpt", "claude", "llm", "agent", "agente", "curso", "course", "class",
    "training", "formacao", "mentoria", "template", "plantilla", "planilha", "notion",
    "sheet", "sheets", "excel", "dashboard", "tracker", "app", "saas", "micro-saas",
    "software", "tool", "ferramenta", "herramienta", "plugin", "extension", "extensao",
    "guia", "guide", "ebook", "e-book", "playbook", "manual", "prompt", "prompts",
    "system", "sistema", "automation", "automacao", "workflow", "n8n", "make", "zapier",
    "canva", "obsidian", "power bi", "crm", "generator", "gerador"
]

PHYSICAL_BLOCKLIST = [
    "garrafa", "bottle", "creatina", "whey", "suplemento", "projetor", "projector",
    "fone", "headphone", "earbud", "air fryer", "fritadeira", "cafeteira", "espresso",
    "smartwatch", "relogio", "watch", "pistola", "massage", "massagem", "tapete", "mat",
    "roupa", "tenis", "sapato", "mochila", "bolsa", "copo", "caneca", "mate", "chimarrao",
    "cadeira", "mesa", "lampada", "led", "camera", "celular", "iphone", "samsung",
    "frete", "shipping", "entrega fisica", "aliexpress", "shopee"
]

DEFAULT_IMAGES = {
    "Cursos & IA": "https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=800&q=80",
    "Templates & Planilhas": "https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=800&q=80",
    "Ferramentas & Micro-SaaS": "https://images.unsplash.com/photo-1633356122544-f134324a6cee?auto=format&fit=crop&w=800&q=80",
    "E-books & Guias Práticos": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=800&q=80"
}

def is_digital_opportunity(term, nicho="geral"):
    t = term.lower()
    if any(bad in t for bad in PHYSICAL_BLOCKLIST):
        return False
    if nicho == "ia":
        return any(w in t for w in ["ai", "ia", "gpt", "claude", "agent", "prompt", "automation", "automacao", "n8n", "curso", "course"])
    if nicho == "planilhas":
        return any(w in t for w in ["template", "plantilla", "planilha", "notion", "sheet", "sheets", "excel", "tracker", "dashboard", "sistema", "canva"])
    if nicho == "saas":
        return any(w in t for w in ["app", "saas", "software", "tool", "ferramenta", "herramienta", "plugin", "extension", "ai", "ia", "generator"])
    return any(w in t for w in DIGITAL_KEYWORDS)

def classify_digital_format(term):
    t = term.lower()
    if any(k in t for k in ["template", "plantilla", "planilha", "notion", "sheet", "sheets", "excel", "dashboard", "tracker", "canva", "crm"]):
        return "Templates & Planilhas"
    if any(k in t for k in ["saas", "app", "software", "tool", "ferramenta", "herramienta", "plugin", "extension", "generator"]):
        return "Ferramentas & Micro-SaaS"
    if any(k in t for k in ["ebook", "e-book", "guia", "guide", "playbook", "manual", "prompt", "prompts"]):
        return "E-books & Guias Práticos"
    return "Cursos & IA"

def fetch_google_trends_rss(geo_code):
    results = []
    try:
        resp = requests.get(f"https://trends.google.com/trending/rss?geo={geo_code}", headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        if resp.status_code == 200:
            root = ET.fromstring(resp.content)
            for item in root.findall(".//item"):
                title_el = item.find("title")
                link_el = item.find("link")
                if title_el is not None and title_el.text:
                    term = title_el.text.strip()
                    exact_url = link_el.text.strip() if (link_el is not None and link_el.text) else f"https://trends.google.com/trends/explore?geo={geo_code}&q={requests.utils.quote(term)}"
                    results.append((term, exact_url))
    except Exception:
        pass
    return results

def fetch_native_autocomplete(geo_code, gl, hl, prefixes):
    results = []
    for p in prefixes:
        try:
            url = f"https://suggestqueries.google.com/complete/search?client=firefox&hl={hl}&gl={gl}&q={requests.utils.quote(p)}"
            resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                if len(data) > 1:
                    for s in data[1][:8]:
                        term = s.strip()
                        exact_url = f"https://trends.google.com/trends/explore?geo={geo_code}&q={requests.utils.quote(term)}"
                        results.append((term, exact_url))
        except Exception:
            continue
    return results

def fetch_product_hunt_us():
    results = []
    try:
        resp = requests.get("https://www.producthunt.com/feed", headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        if resp.status_code == 200:
            root = ET.fromstring(resp.content)
            for entry in root.findall(".//{http://www.w3.org/2005/Atom}entry")[:18]:
                title_el = entry.find("{http://www.w3.org/2005/Atom}title")
                link_el = entry.find("{http://www.w3.org/2005/Atom}link")
                if title_el is not None and title_el.text:
                    term = title_el.text.strip()
                    exact_url = link_el.attrib.get("href", "https://www.producthunt.com/") if link_el is not None else "https://www.producthunt.com/"
                    results.append((term, exact_url))
    except Exception:
        pass
    return results

def fetch_reddit_digital_opportunities():
    subreddits = ["SideProject", "ProductivityApps", "Notion", "ChatGPTPro", "SaaS", "n8n"]
    results = []
    headers = {"User-Agent": "Mozilla/5.0 (compatible; FaroGlobalDigitalBot/4.0)"}
    for sub in subreddits:
        try:
            url = f"https://www.reddit.com/r/{sub}/top.json?t=day&limit=6"
            resp = requests.get(url, headers=headers, timeout=8)
            if resp.status_code == 200:
                posts = resp.json().get("data", {}).get("children", [])
                for post in posts:
                    data = post.get("data", {})
                    title = data.get("title", "").strip()
                    permalink = data.get("permalink", "")
                    if 8 <= len(title) <= 95 and permalink:
                        exact_post_url = f"https://www.reddit.com{permalink}"
                        results.append((title, exact_post_url))
        except Exception:
            continue
    return results

def save_digital_opportunity(c, conn, term_origin, term_br, continent, region_label, source_name, exact_source_url, direct_product_url=None, geo_code="US"):
    if not is_digital_opportunity(term_origin) or not is_digital_opportunity(term_br):
        return
    fmt = classify_digital_format(term_br)
    offer_tag = "recorrencia" if fmt == "Ferramentas & Micro-SaaS" else ("ticket_baixo" if fmt in ("Templates & Planilhas", "E-books & Guias Práticos") else "acesso_imediato")
    price_prefix = "Modalidade" if fmt in ("Ferramentas & Micro-SaaS", "Cursos & IA") else "A partir de"
    price_value = "PLANO GRÁTIS + PRO" if fmt == "Ferramentas & Micro-SaaS" else ("R$ 47" if fmt in ("Templates & Planilhas", "E-books & Guias Práticos") else "ACESSO IMEDIATO")
    social_proof = "★ 4.9 • 100% Digital • Entrega Imediata"
    desc = f"Ativo digital captado ao vivo via {source_name} ({region_label}) com alta demanda e entrega 100% online."
    why = f"Tendência digital validada em {region_label} via {source_name}, sem estoque."
    audience = "Empreendedores digitais, profissionais remotos e criadores."
    img_url = DEFAULT_IMAGES.get(fmt)
    final_direct_url = direct_product_url or exact_source_url
    gap_score = 96 if geo_code in ("US", "GB", "DE") else 93

    try:
        c.execute('''
            INSERT INTO opportunities (
                term_origin, term_br, continent, region, format_type, offer_tag, description,
                why_trending, target_audience, source_name, price_prefix, price_value, social_proof,
                image_url, is_featured, gap_score, trend_source_url, br_market_url, supplier_url, affiliate_url, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            term_origin, term_br, continent, region_label, fmt, offer_tag, desc, why, audience,
            source_name, price_prefix, price_value, social_proof, img_url, 0, gap_score,
            exact_source_url, final_direct_url, final_direct_url, final_direct_url, datetime.now().strftime("%d/%m/%Y %H:%M")
        ))
        conn.commit()
    except sqlite3.IntegrityError:
        pass

def run_radar_cycle(nicho="geral"):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    translator = GoogleTranslator(source='auto', target='pt')

    br_prefixes = ["melhor curso de ia ", "ferramenta de ia para ", "planilha automatica de ", "template notion para ", "ebook guia pratico de ", "prompts chatgpt para "]
    for term, exact_url in fetch_google_trends_rss("BR") + fetch_native_autocomplete("BR", "br", "pt-BR", br_prefixes):
        if is_digital_opportunity(term, nicho):
            save_digital_opportunity(c, conn, term, term.title(), "Brasil", "Brasil 🇧🇷", "Google Trends BR", exact_url, exact_url, "BR")

    if nicho == "brasil":
        conn.close()
        return

    intl_configs = [
        ("US", "us", "en", "Estados Unidos", "Estados Unidos 🇺🇸", ["best ai tool for ", "best notion template for ", "ai automation course ", "chatgpt prompts for "]),
        ("GB", "gb", "en-GB", "Europa", "Europa (Reino Unido) 🇬🇧", ["best ai workflow ", "notion system template ", "micro saas tool "]),
        ("DE", "de", "de", "Europa", "Europa (Alemanha) 🇩🇪", ["beste ki tool ", "notion vorlage ", "ki kurs "]),
        ("FR", "fr", "fr", "Europa", "Europa (França) 🇫🇷", ["meilleur outil ia ", "modele notion ", "formation ia "]),
        ("AR", "ar", "es-419", "América do Sul", "Argentina 🇦🇷", ["mejor curso de ia ", "plantilla excel ", "herramienta ia "]),
        ("CL", "cl", "es-419", "América do Sul", "Chile 🇨🇱", ["curso de ia ", "plantilla notion ", "plantilla finanzas "]),
        ("CO", "co", "es-419", "América do Sul", "Colômbia 🇨🇴", ["curso productos digitales ", "herramienta ia ", "plantilla automatizada "])
    ]

    for geo, gl, hl, continent, region_label, prefixes in intl_configs:
        for term, exact_url in fetch_google_trends_rss(geo) + fetch_native_autocomplete(geo, gl, hl, prefixes):
            if not is_digital_opportunity(term, nicho):
                continue
            try:
                term_br = translator.translate(term).title()
                save_digital_opportunity(c, conn, term, term_br, continent, region_label, f"Google Trends {geo}", exact_url, exact_url, geo)
                time.sleep(0.3)
            except Exception:
                continue

    if nicho in ("geral", "ia", "saas"):
        for ph_item, ph_exact_url in fetch_product_hunt_us():
            try:
                term_br = translator.translate(ph_item)
                save_digital_opportunity(c, conn, ph_item, term_br, "Estados Unidos", "Estados Unidos 🇺🇸", "Product Hunt US", ph_exact_url, ph_exact_url, "US")
                time.sleep(0.3)
            except Exception:
                continue

    for rd_title, rd_exact_post_url in fetch_reddit_digital_opportunities():
        if is_digital_opportunity(rd_title, nicho):
            try:
                term_br = translator.translate(rd_title)
                save_digital_opportunity(c, conn, rd_title, term_br, "Estados Unidos", "Estados Unidos 🇺🇸", "Comunidade Digital US/EU", rd_exact_post_url, rd_exact_post_url, "US")
                time.sleep(0.3)
            except Exception:
                continue

    conn.close()

@app.route("/")
def index():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM opportunities WHERE is_featured = 1 ORDER BY gap_score DESC, id DESC LIMIT 3")
    featured_items = c.fetchall()
    c.execute("SELECT * FROM opportunities WHERE is_featured = 0 ORDER BY gap_score DESC, id DESC")
    items = c.fetchall()
    conn.close()
    return render_template_string(PUBLIC_HTML, featured_items=featured_items, items=items)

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
    c.execute("SELECT * FROM opportunities ORDER BY is_featured DESC, id DESC")
    items = c.fetchall()
    conn.close()
    return render_template_string(ADMIN_HTML, items=items, msg=request.args.get("msg"))

@app.route("/admin/scan", methods=["POST"])
@login_required
def admin_scan():
    nicho = request.form.get("nicho", "geral")
    threading.Thread(target=run_radar_cycle, args=(nicho,), daemon=True).start()
    return redirect(url_for("admin_panel", msg=f"Varredura digital '{nicho.upper()}' com links diretos iniciada! Atualize em alguns segundos."))

@app.route("/admin/add", methods=["POST"])
@login_required
def admin_add():
    term_br = request.form.get("term_br", "").strip()
    term_origin = request.form.get("term_origin", "").strip() or term_br
    continent = request.form.get("continent", "Brasil")
    region = request.form.get("region", "Brasil 🇧🇷")
    format_type = request.form.get("format_type", "Cursos & IA")
    offer_tag = request.form.get("offer_tag", "ticket_baixo")
    price_prefix = request.form.get("price_prefix", "A partir de")
    price_value = request.form.get("price_value", "R$ 47")
    social_proof = request.form.get("social_proof", "★ 4.9 • 100% Digital • Entrega Imediata")
    image_url = request.form.get("image_url", "").strip() or DEFAULT_IMAGES.get(format_type)
    is_featured = 1 if request.form.get("is_featured") == "1" else 0
    affiliate_url = request.form.get("affiliate_url", "").strip()
    description = request.form.get("description", "").strip()

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('''
            INSERT INTO opportunities (
                term_origin, term_br, continent, region, format_type, offer_tag, description,
                why_trending, target_audience, source_name, price_prefix, price_value, social_proof,
                image_url, is_featured, gap_score, trend_source_url, br_market_url, supplier_url, affiliate_url, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            term_origin, term_br, continent, region, format_type, offer_tag, description,
            "Curadoria digital administrativa.", "Público digital qualificado.", "Curadoria Manual",
            price_prefix, price_value, social_proof, image_url, is_featured, 96,
            affiliate_url, affiliate_url, affiliate_url, affiliate_url, datetime.now().strftime("%d/%m/%Y %H:%M")
        ))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return redirect(url_for("admin_panel", msg="Erro: Já existe um produto com esse identificador."))
    conn.close()
    return redirect(url_for("admin_panel", msg="Produto digital publicado com link exato!"))

@app.route("/admin/update/<int:item_id>", methods=["POST"])
@login_required
def admin_update(item_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE opportunities SET price_value = ?, affiliate_url = ? WHERE id = ?", (request.form.get("price_value", "").strip(), request.form.get("affiliate_url", "").strip(), item_id))
    conn.commit()
    conn.close()
    return redirect(url_for("admin_panel", msg="Preço e link atualizados!"))

@app.route("/admin/toggle_featured/<int:item_id>", methods=["POST"])
@login_required
def admin_toggle_featured(item_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE opportunities SET is_featured = CASE WHEN is_featured = 1 THEN 0 ELSE 1 END WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin_panel", msg="Destaque atualizado!"))

@app.route("/admin/delete/<int:item_id>", methods=["POST"])
@login_required
def admin_delete(item_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM opportunities WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("admin_panel", msg="Produto digital removido."))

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
    threading.Thread(target=run_radar_cycle, args=(nicho,), daemon=True).start()
    return jsonify({"status": "started", "nicho": nicho, "mode": "exact_urls_digital"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
