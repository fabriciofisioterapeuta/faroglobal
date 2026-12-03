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

app = Flask(__name__)

# --- CONFIGURAÇÕES DE SEGURANÇA ---
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "faroglobal-secret-key-2026")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@2026!")
CRON_SECRET_KEY = os.environ.get("CRON_SECRET_KEY", "radar2026")
VIP_CHANNEL_URL = os.environ.get("VIP_CHANNEL_URL", "https://t.me/")
DB_PATH = "faroglobal_digital_v9.db"

# --- PROTEÇÃO ANTI-FORÇA BRUTA ---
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

# --- BANCO DE DADOS 100% DIGITAL (45 ATIVOS DIGITAIS PRÉ-CARREGADOS) ---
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
            # TOP 3 DESTAQUES DA SEMANA
            ("AI Workflow Automation Course", "Curso Completo de Automação com IA (Sem Código)", "Estados Unidos", "Estados Unidos 🇺🇸", "Cursos & IA", "acesso_imediato", "Treinamento prático para automatizar atendimento, prospecção e vendas usando agentes de IA no n8n e Make.", "Explosão de buscas nos EUA por fluxos de automação empresarial com baixa concorrência em português.", "Empreendedores digitais, gestores de tráfego, agências e consultores.", "Google Trends US", "Modalidade", "ACESSO VITALÍCIO", "★ 4.9 • Validado nos EUA • Entrega imediata", "https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=800&q=80", 1, 99, "https://trends.google.com/trends/explore?geo=US&q=AI%20Workflow%20Automation", "https://hotmart.com/pt-br/marketplace/produtos?q=automacao+ia", "https://hotmart.com/pt-br/marketplace/produtos?q=automacao+ia", "https://kiwify.com.br", now_str),
            ("Notion Second Brain 2026 System", "Sistema Segundo Cérebro no Notion (Gestão Total)", "Europa", "Europa (Reino Unido) 🇬🇧", "Templates & Planilhas", "ticket_baixo", "Template completo de gestão de projetos, finanças, hábitos e metas pessoais pronto para duplicar com 1 clique.", "Margem de 100%, custo zero de entrega e altíssima conversão entre profissionais e estudantes.", "Estudantes universitários, freelancers, criadores e gestores.", "Google Trends UK", "A partir de", "R$ 47", "★ 4.9 • Entrega imediata • Modelo Notion", "https://images.unsplash.com/photo-1484480974693-6ca0a78fb36b?auto=format&fit=crop&w=800&q=80", 1, 98, "https://trends.google.com/trends/explore?geo=GB&q=Notion%20Second%20Brain", "https://hotmart.com/pt-br/marketplace/produtos?q=template+notion", "https://www.notion.so/templates/search?query=second+brain", "https://hotmart.com", now_str),
            ("AI Video Dubbing & Avatar Studio", "Ferramenta SaaS de Dublagem & Vídeos com Avatares de IA", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Plataforma web que traduz e dubla vídeos com sincronia labial perfeita em dezenas de idiomas em segundos.", "Forte adoção por criadores de conteúdo, canais dark e infoprodutores que escalam globalmente.", "YouTubers, afiliados, social media e professores online.", "Product Hunt US", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Viral EUA • 100% Online", "https://images.unsplash.com/photo-1633356122544-f134324a6cee?auto=format&fit=crop&w=800&q=80", 1, 97, "https://trends.google.com/trends/explore?geo=US&q=AI%20Video%20Dubbing", "https://www.google.com/search?q=AI+Video+Dubbing+Tool", "https://www.google.com/search?q=AI+Video+Dubbing+Tool", "https://kiwify.com.br", now_str),

            # BRASIL (12 ATIVOS DIGITAIS)
            ("Curso Automação WhatsApp & IA BR", "Formação Prática de IA & Automação Comercial no WhatsApp", "Brasil", "Brasil 🇧🇷", "Cursos & IA", "acesso_imediato", "Treinamento passo a passo para montar atendentes virtuais no WhatsApp que qualificam leads e fecham vendas 24h.", "Demanda crescente por redução de custos operacionais em clínicas, escritórios e negócios locais.", "Donos de negócios locais, clínicas, infoprodutores e gestores.", "Google Autocomplete BR", "Modalidade", "ACESSO IMEDIATO", "★ 4.9 • Hotmart/Kiwify • Passo a passo", "https://images.unsplash.com/photo-1611162617474-5b21e879e113?auto=format&fit=crop&w=800&q=80", 0, 96, "https://trends.google.com.br/trends/explore?geo=BR&q=Automacao%20WhatsApp%20IA", "https://hotmart.com/pt-br/marketplace/produtos?q=automacao+whatsapp+ia", "https://hotmart.com/pt-br/marketplace/produtos?q=automacao+whatsapp+ia", "https://kiwify.com.br", now_str),
            ("Planilha Controle Financeiro 2026 BR", "Planilha Automática de Finanças Pessoais & Investimentos", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Dashboard pronto em Excel e Google Sheets com gráficos automáticos para organizar orçamento, dívidas e metas.", "Produto digital de ticket acessível e altíssima conversão no início e fechamento de cada mês.", "Assalariados, autônomos, casais e investidores iniciantes.", "Google Autocomplete BR", "A partir de", "R$ 37", "★ 4.9 • Entrega imediata • Excel & Sheets", "https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&fit=crop&w=800&q=80", 0, 95, "https://trends.google.com.br/trends/explore?geo=BR&q=Planilha%20Controle%20Financeiro", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+controle+financeiro", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+controle+financeiro", "https://kiwify.com.br", now_str),
            ("Pack 500 Prompts ChatGPT & Claude BR", "Biblioteca de 500 Prompts Profissionais para Negócios & Marketing", "Brasil", "Brasil 🇧🇷", "E-books & Guias Práticos", "ticket_baixo", "Coleção organizada de comandos prontos para copiar e colar na criação de anúncios, roteiros, e-mails e contratos.", "Compra por impulso de altíssima margem e utilidade imediata para quem usa IA no trabalho.", "Social media, copywriters, advogados, médicos e empreendedores.", "Google Trends BR", "A partir de", "R$ 29", "★ 4.8 • Cópia imediata • Uso vitalício", "https://images.unsplash.com/photo-1620712943543-bcc4688e7485?auto=format&fit=crop&w=800&q=80", 0, 94, "https://trends.google.com.br/trends/explore?geo=BR&q=Prompts%20ChatGPT", "https://hotmart.com/pt-br/marketplace/produtos?q=prompts+chatgpt", "https://hotmart.com/pt-br/marketplace/produtos?q=prompts+chatgpt", "https://kiwify.com.br", now_str),
            ("Planilha Precificação & Fluxo MEI", "Sistema em Planilha de Precificação, Custos e Fluxo de Caixa MEI", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Ferramenta pronta para pequenos prestadores de serviço e lojistas calcularem margem real e imposto sem erro.", "Mais de 15 milhões de MEIs ativos no Brasil buscando controle financeiro simples.", "Microempreendedores individuais, autônomos e prestadores de serviço.", "Google Autocomplete BR", "A partir de", "R$ 47", "★ 4.9 • Sem mensalidade • Excel & Sheets", "https://images.unsplash.com/photo-1460925895917-afdab827c52f?auto=format&fit=crop&w=800&q=80", 0, 93, "https://trends.google.com.br/trends/explore?geo=BR&q=Planilha%20Fluxo%20de%20Caixa%20MEI", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+mei", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+mei", "https://kiwify.com.br", now_str),
            ("Guia Prático Tráfego Pago com IA", "Playbook Completo de Anúncios no Meta Ads & Google Ads com IA", "Brasil", "Brasil 🇧🇷", "E-books & Guias Práticos", "ticket_baixo", "Manual direto ao ponto mostrando como criar criativos, públicos e campanhas lucrativas usando inteligência artificial.", "Alta procura por donos de negócios que querem anunciar sem depender de agências caras.", "Comerciantes, profissionais liberais e iniciantes no marketing digital.", "Google Trends BR", "A partir de", "R$ 57", "★ 4.8 • Leitura rápida • Acesso imediato", "https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com.br/trends/explore?geo=BR&q=Trafego%20Pago%20IA", "https://hotmart.com/pt-br/marketplace/produtos?q=trafego+pago+ia", "https://hotmart.com/pt-br/marketplace/produtos?q=trafego+pago+ia", "https://hotmart.com", now_str),
            ("Pack Templates Canva Editáveis Pro BR", "Pacote com +300 Artes Editáveis no Canva para Redes Sociais", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Modelos prontos para posts, carrosséis, stories e capas de Reels em diversos nichos profissionais.", "Economiza horas de design e funciona até na versão gratuita do Canva.", "Social media, clínicas, corretores, personal trainers e infoprodutores.", "Google Autocomplete BR", "A partir de", "R$ 37", "★ 4.9 • Canva Grátis • Uso imediato", "https://images.unsplash.com/photo-1611162616305-c69b3fa7fbe0?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com.br/trends/explore?geo=BR&q=Pack%20Canva%20Editavel", "https://hotmart.com/pt-br/marketplace/produtos?q=pack+canva", "https://hotmart.com/pt-br/marketplace/produtos?q=pack+canva", "https://kiwify.com.br", now_str),
            ("Planilha Gestão de Treinos & Corrida BR", "Planilha Inteligente de Periodização de Corrida e Musculação", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Calculadora automática de pace, zonas cardíacas, volume semanal de treino e evolução de cargas.", "Boom das assessorias de corrida de rua e praticantes buscando organização de treinos.", "Corredores amadores, treinadores, estudantes de Ed. Física e atletas.", "Google Autocomplete BR", "A partir de", "R$ 39", "★ 4.9 • Excel & Sheets • Uso imediato", "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com.br/trends/explore?geo=BR&q=Planilha%20Treino%20Corrida", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+treino+corrida", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+treino+corrida", "https://kiwify.com.br", now_str),
            ("Curso Excel & Power BI do Zero ao Dashboard", "Formação Completa em Excel Avançado, Fórmulas e Dashboards BI", "Brasil", "Brasil 🇧🇷", "Cursos & IA", "acesso_imediato", "Curso prático focado em relatórios corporativos automatizados, tabelas dinâmicas e indicadores visuais.", "Um dos treinamentos mais buscados o ano inteiro para recolocação e promoção profissional.", "Analistas administrativos, estudantes, gestores e empreendedores.", "Google Trends BR", "Modalidade", "ACESSO VITALÍCIO", "★ 4.9 • Certificado • Aulas práticas", "https://images.unsplash.com/photo-1543286386-713bdd548da4?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com.br/trends/explore?geo=BR&q=Curso%20Excel%20Power%20BI", "https://hotmart.com/pt-br/marketplace/produtos?q=curso+excel+power+bi", "https://hotmart.com/pt-br/marketplace/produtos?q=curso+excel+power+bi", "https://hotmart.com", now_str),
            ("CRM Comercial em Notion & Sheets BR", "Funil de Vendas & CRM Pronto para Equipes Comerciais", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Pipeline visual de leads, histórico de follow-up, metas de comissão e taxa de conversão automática.", "Substitui CRMs caros com mensalidade em dólar para pequenas operações.", "Vendedores, corretores de imóveis, agências e consultores.", "Google Autocomplete BR", "A partir de", "R$ 49", "★ 4.8 • Sem mensalidade • Pronta entrega", "https://images.unsplash.com/photo-1507925921958-8a62f3d1a50d?auto=format&fit=crop&w=800&q=80", 0, 90, "https://trends.google.com.br/trends/explore?geo=BR&q=Planilha%20CRM%20Vendas", "https://hotmart.com/pt-br/marketplace/produtos?q=crm+planilha+notion", "https://hotmart.com/pt-br/marketplace/produtos?q=crm+planilha+notion", "https://kiwify.com.br", now_str),
            ("E-book Receitas Fit & Marmitas Congeladas", "Guia Digital com 120 Receitas Saudáveis & Cardápio Semanal", "Brasil", "Brasil 🇧🇷", "E-books & Guias Práticos", "ticket_baixo", "Manual ilustrado com lista de compras, tabela nutricional e passo a passo para preparar refeições da semana.", "Nicho perene de altíssima conversão por impulso e custo de produção zero.", "Público fitness, trabalhadores sem tempo e famílias.", "Google Trends BR", "A partir de", "R$ 27", "★ 4.8 • PDF Ilustrado • Download imediato", "https://images.unsplash.com/photo-1490645935967-10de6ba17061?auto=format&fit=crop&w=800&q=80", 0, 90, "https://trends.google.com.br/trends/explore?geo=BR&q=Ebook%20Receitas%20Fit", "https://hotmart.com/pt-br/marketplace/produtos?q=ebook+receitas+fit", "https://hotmart.com/pt-br/marketplace/produtos?q=ebook+receitas+fit", "https://kiwify.com.br", now_str),
            ("Kit Contratos & Propostas Comerciais BR", "Pacote de Modelos Editáveis de Contratos, Recibos e Propostas", "Brasil", "Brasil 🇧🇷", "E-books & Guias Práticos", "ticket_baixo", "Documentos prontos em Word e Google Docs para prestação de serviços, parcerias, exclusividade e NDA.", "Evita custos jurídicos iniciais para autônomos, clínicas e prestadores de serviço.", "Prestadores de serviço, freelancers, clínicas e pequenos empresários.", "Google Autocomplete BR", "A partir de", "R$ 47", "★ 4.9 • Editável Word/Docs • Acesso imediato", "https://images.unsplash.com/photo-1450101499163-c8848c66ca85?auto=format&fit=crop&w=800&q=80", 0, 89, "https://trends.google.com.br/trends/explore?geo=BR&q=Modelos%20Contratos%20Editaveis", "https://hotmart.com/pt-br/marketplace/produtos?q=kit+contratos+editaveis", "https://hotmart.com/pt-br/marketplace/produtos?q=kit+contratos+editaveis", "https://kiwify.com.br", now_str),
            ("Gerador de Landing Pages & Copy com IA", "Ferramenta Web para Criar Páginas de Venda de Alta Conversão", "Brasil", "Brasil 🇧🇷", "Ferramentas & Micro-SaaS", "recorrencia", "Plataforma online que escreve a copy persuasiva e monta o layout responsivo pronto para publicar.", "Permite lançar ofertas digitais em minutos sem precisar contratar designer ou programador.", "Infoprodutores, afiliados, gestores de tráfego e lançadores.", "Radar Digital BR", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.8 • 100% Online • Sem código", "https://images.unsplash.com/photo-1555066931-4365d14bab8c?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com.br/trends/explore?geo=BR&q=Criar%20Landing%20Page%20IA", "https://www.google.com/search?q=Gerador+Landing+Page+IA", "https://www.google.com/search?q=Gerador+Landing+Page+IA", "https://kiwify.com.br", now_str),

            # ESTADOS UNIDOS (10 ATIVOS DIGITAIS)
            ("Prompt Engineering Masterclass", "Formação Engenharia de Prompts para Produtividade Executiva", "Estados Unidos", "Estados Unidos 🇺🇸", "Cursos & IA", "acesso_imediato", "Metodologia americana estruturada para extrair análises, relatórios e automações complexas de LLMs.", "Alta procura por profissionais buscando ganhar horas de trabalho por semana.", "Consultores, analistas, gestores, advogados e professores.", "Google Trends US", "A partir de", "R$ 67", "★ 4.9 • Top IA EUA • Acesso imediato", "https://images.unsplash.com/photo-1655720828018-edd2daec9349?auto=format&fit=crop&w=800&q=80", 0, 95, "https://trends.google.com/trends/explore?geo=US&q=Prompt%20Engineering", "https://hotmart.com/pt-br/marketplace/produtos?q=engenharia+de+prompts", "https://hotmart.com/pt-br/marketplace/produtos?q=engenharia+de+prompts", "https://hotmart.com", now_str),
            ("AI Voice Agent & Phone Receptionist SaaS", "Agente de Voz com IA para Atendimento Telefônico e Agendamentos", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Software na nuvem que atende ligações, responde dúvidas e marca horários na agenda automaticamente.", "Tendência número 1 nos EUA para clínicas, imobiliárias e escritórios de serviços.", "Clínicas médicas/odontológicas, imobiliárias e agências.", "Product Hunt US", "Modalidade", "ASSINATURA SAAS", "★ 4.9 • Tendência US • Receita recorrente", "https://images.unsplash.com/photo-1589254065878-42c9da997008?auto=format&fit=crop&w=800&q=80", 0, 96, "https://trends.google.com/trends/explore?geo=US&q=AI%20Voice%20Agent", "https://www.google.com/search?q=AI+Voice+Agent+SaaS", "https://www.google.com/search?q=AI+Voice+Agent+SaaS", "https://kiwify.com.br", now_str),
            ("Micro-SaaS Boilerplate & No-Code Kit", "Kit Completo para Criar e Lançar Micro-SaaS Lucrativos", "Estados Unidos", "Estados Unidos 🇺🇸", "Cursos & IA", "acesso_imediato", "Arquitetura pronta e treinamento para colocar aplicativos web pagos no ar em poucos dias.", "Forte movimento de criadores solo monetizando pequenas ferramentas por assinatura.", "Desenvolvedores, criadores digitais e empreendedores de tecnologia.", "Reddit SideProject US", "A partir de", "R$ 97", "★ 4.8 • Viral IndieHackers • Acesso vitalício", "https://images.unsplash.com/photo-1555066931-4365d14bab8c?auto=format&fit=crop&w=800&q=80", 0, 93, "https://trends.google.com/trends/explore?geo=US&q=Micro%20SaaS%20Template", "https://hotmart.com/pt-br/marketplace/produtos?q=criar+micro+saas", "https://www.google.com/search?q=Micro+SaaS+Boilerplate", "https://hotmart.com", now_str),
            ("n8n AI Agents Template Vault US", "Cofre com +100 Fluxos Prontos de Agentes de IA no n8n", "Estados Unidos", "Estados Unidos 🇺🇸", "Templates & Planilhas", "ticket_baixo", "Arquivos JSON prontos para importar no n8n: scraping, atendimento WhatsApp, e-mail e postagens automáticas.", "Explosão de demanda global por automações plug-and-play sem precisar programar do zero.", "Gestores de automação, agências de IA e desenvolvedores.", "Reddit n8n US", "A partir de", "R$ 59", "★ 4.9 • Arquivos JSON • Importação rápida", "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=800&q=80", 0, 96, "https://trends.google.com/trends/explore?geo=US&q=n8n%20ai%20agent%20templates", "https://hotmart.com/pt-br/marketplace/produtos?q=templates+n8n", "https://n8n.io/workflows/", "https://kiwify.com.br", now_str),
            ("AI Short-Form Video Clipper SaaS", "Ferramenta de IA que Transforma Vídeos Longos em Cortes Virais", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Identifica automaticamente os melhores momentos de podcasts/aulas, adiciona legendas dinâmicas e exporta em 9:16.", "Ferramenta indispensável para criadores de Reels, TikTok e YouTube Shorts.", "Podcasters, criadores de conteúdo, social media e infoprodutores.", "Product Hunt US", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Viral Criadores • 100% Web", "https://images.unsplash.com/photo-1536240478700-b869070f9279?auto=format&fit=crop&w=800&q=80", 0, 94, "https://trends.google.com/trends/explore?geo=US&q=AI%20Video%20Clipper", "https://www.google.com/search?q=AI+Video+Clipper+Shorts", "https://www.google.com/search?q=AI+Video+Clipper+Shorts", "https://kiwify.com.br", now_str),
            ("Notion Content Creator Studio US", "Sistema Completo de Planejamento & Roteiros para YouTube/TikTok", "Estados Unidos", "Estados Unidos 🇺🇸", "Templates & Planilhas", "ticket_baixo", "Workspace no Notion para organizar ideias virais, calendário editorial, patrocínios e métricas de canal.", "Altíssima conversão entre criadores digitais buscando consistência de publicação.", "YouTubers, TikTokers, produtores de conteúdo e social media.", "Google Trends US", "A partir de", "R$ 47", "★ 4.9 • Top Criadores • Duplicação 1 clique", "https://images.unsplash.com/photo-1611162617213-7d7a39e9b1d7?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com/trends/explore?geo=US&q=Notion%20Content%20Creator%20Template", "https://www.notion.so/templates/search?query=content+creator", "https://www.notion.so/templates/search?query=content+creator", "https://hotmart.com", now_str),
            ("AI Meeting Note Taker & Summary App", "Assistente de IA que Grava, Transcreve e Resume Reuniões Online", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Conecta-se ao Zoom, Meet e Teams para gerar atas executivas e listas de tarefas automaticamente.", "Adoção massiva em equipes remotas e consultorias nos Estados Unidos.", "Executivos, gerentes de projeto, consultores e equipes remotas.", "Product Hunt US", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Produtividade • Zoom & Meet", "https://images.unsplash.com/photo-1552664730-d307ca884978?auto=format&fit=crop&w=800&q=80", 0, 93, "https://trends.google.com/trends/explore?geo=US&q=AI%20Meeting%20Note%20Taker", "https://www.google.com/search?q=AI+Meeting+Note+Taker", "https://www.google.com/search?q=AI+Meeting+Note+Taker", "https://kiwify.com.br", now_str),
            ("Faceless YouTube Automation Playbook", "Guia Completo de Canais Dark Automatizados com IA", "Estados Unidos", "Estados Unidos 🇺🇸", "E-books & Guias Práticos", "ticket_baixo", "Passo a passo de escolha de nichos lucrativos em dólar, roteiros com IA, narração neural e monetização.", "Muito procurado por quem deseja monetizar em dólar sem precisar aparecer na câmera.", "Afiliados, criadores digitais e buscadores de renda extra online.", "Google Trends US", "A partir de", "R$ 57", "★ 4.8 • Monetização USD • Passo a passo", "https://images.unsplash.com/photo-1611162616475-46b635cb6868?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com/trends/explore?geo=US&q=Faceless%20YouTube%20AI", "https://hotmart.com/pt-br/marketplace/produtos?q=canal+dark+ia", "https://hotmart.com/pt-br/marketplace/produtos?q=canal+dark+ia", "https://hotmart.com", now_str),
            ("AI Resume & LinkedIn Optimizer Tool", "Ferramenta de IA para Otimização de Currículos & Perfil LinkedIn", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "ticket_baixo", "Analisa vagas desejadas e reescreve currículos para passar nos filtros automáticos (ATS) de recrutadores.", "Forte demanda de profissionais buscando vagas remotas internacionais.", "Profissionais em transição de carreira, estudantes e candidatos remotos.", "Reddit ProductivityApps", "Modalidade", "ACESSO ONLINE", "★ 4.8 • Carreira Global • Uso imediato", "https://images.unsplash.com/photo-1586281380349-632531db7ed4?auto=format&fit=crop&w=800&q=80", 0, 90, "https://trends.google.com/trends/explore?geo=US&q=AI%20Resume%20Builder", "https://www.google.com/search?q=AI+Resume+Optimizer", "https://www.google.com/search?q=AI+Resume+Optimizer", "https://kiwify.com.br", now_str),
            ("Excel Financial Modeling & Startup Kit", "Kit de Modelagem Financeira, Valuation e Pitch Deck", "Estados Unidos", "Estados Unidos 🇺🇸", "Templates & Planilhas", "ticket_baixo", "Planilhas profissionais de projeção de fluxo de caixa, CAC, LTV e apresentações para investidores.", "Padrão ouro utilizado por fundadores de startups e consultores financeiros.", "Fundadores, consultores financeiros, estudantes de MBA e gestores.", "Google Trends US", "A partir de", "R$ 67", "★ 4.9 • Padrão Wall St • Excel & Slides", "https://images.unsplash.com/photo-1554224154-26032ffc0d07?auto=format&fit=crop&w=800&q=80", 0, 90, "https://trends.google.com/trends/explore?geo=US&q=Startup%20Financial%20Model%20Excel", "https://hotmart.com/pt-br/marketplace/produtos?q=modelagem+financeira+excel", "https://hotmart.com/pt-br/marketplace/produtos?q=modelagem+financeira+excel", "https://hotmart.com", now_str),

            # EUROPA (10 ATIVOS DIGITAIS)
            ("Notion Freelancer & Agency OS", "Painel Operacional Completo para Freelancers e Agências no Notion", "Europa", "Europa (Reino Unido) 🇬🇧", "Templates & Planilhas", "ticket_baixo", "Workspace pronto para gerenciar clientes, propostas, prazos, entregas e faturamento em um único link.", "Altíssima adoção entre trabalhadores remotos e consultores independentes na Europa.", "Designers, editores de vídeo, gestores de tráfego e programadores.", "Google Trends UK", "A partir de", "R$ 59", "★ 4.9 • Top UK • Duplicação em 1 clique", "https://images.unsplash.com/photo-1507925921958-8a62f3d1a50d?auto=format&fit=crop&w=800&q=80", 0, 94, "https://trends.google.com/trends/explore?geo=GB&q=Notion%20Freelancer%20Template", "https://hotmart.com/pt-br/marketplace/produtos?q=notion+freelancer", "https://www.notion.so/templates/search?query=freelancer", "https://hotmart.com", now_str),
            ("AI SEO & Blog Content Generator", "Ferramenta Web de Criação de Artigos Otimizados para Google", "Europa", "Europa (Alemanha) 🇩🇪", "Ferramentas & Micro-SaaS", "recorrencia", "Plataforma que pesquisa palavras-chave e estrutura artigos completos prontos para ranquear no Google.", "Muito procurada por afiliados e portais de conteúdo buscando tráfego orgânico gratuito.", "Blogueiros, afiliados, redatores e donos de e-commerce.", "Google Trends DE", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.8 • Top EU • 100% Web", "https://images.unsplash.com/photo-1432888498266-38ffec3eaf0a?auto=format&fit=crop&w=800&q=80", 0, 93, "https://trends.google.com/trends/explore?geo=DE&q=AI%20SEO%20Writer", "https://www.google.com/search?q=AI+SEO+Content+Generator", "https://www.google.com/search?q=AI+SEO+Content+Generator", "https://kiwify.com.br", now_str),
            ("Habit & Fitness Tracker Notion + Sheets", "Sistema Digital de Treinos, Dieta e Hábitos Diários", "Europa", "Europa (França) 🇫🇷", "Templates & Planilhas", "ticket_baixo", "Painel visual interativo para acompanhar evolução física, calorias, treinos e consistência semanal.", "Produto perene de altíssima aceitação no nicho de saúde, corrida e bem-estar.", "Praticantes de musculação, corredores e público fitness.", "Google Trends FR", "A partir de", "R$ 39", "★ 4.9 • Uso diário • Celular e PC", "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com/trends/explore?geo=FR&q=Notion%20Habit%20Tracker", "https://hotmart.com/pt-br/marketplace/produtos?q=template+habitos+treino", "https://www.notion.so/templates/search?query=habit+tracker", "https://kiwify.com.br", now_str),
            ("Notion Student & Exam Planner UK", "Sistema de Estudos, Revisão Espaçada e Controle de Provas", "Europa", "Europa (Reino Unido) 🇬🇧", "Templates & Planilhas", "ticket_baixo", "Organizador acadêmico com cronograma de revisões, flashcards integrados e controle de notas.", "Campeão de vendas no Reino Unido entre universitários e estudantes de concursos/residências.", "Universitários, concurseiros, vestibulandos e pós-graduandos.", "Google Trends UK", "A partir de", "R$ 37", "★ 4.9 • Top Estudantes • Notion Grátis", "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com/trends/explore?geo=GB&q=Notion%20Student%20Planner", "https://www.notion.so/templates/search?query=student+planner", "https://www.notion.so/templates/search?query=student+planner", "https://hotmart.com", now_str),
            ("AI Language Tutor & Conversation App", "Aplicativo de Conversação em Idiomas com Tutor de IA 24h", "Europa", "Europa (Espanha) 🇪🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Prática realista de inglês, espanhol, alemão e francês por voz com correção gramatical instantânea.", "Substitui aulas particulares caras com disponibilidade 24 horas no celular.", "Estudantes de idiomas, viajantes e profissionais internacionais.", "Google Trends ES", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Top Idiomas EU • Voz em tempo real", "https://images.unsplash.com/photo-1543109740-4bdb38fda756?auto=format&fit=crop&w=800&q=80", 0, 93, "https://trends.google.com/trends/explore?geo=ES&q=AI%20Language%20Tutor", "https://www.google.com/search?q=AI+Language+Tutor+App", "https://www.google.com/search?q=AI+Language+Tutor+App", "https://kiwify.com.br", now_str),
            ("AI Presentation & Pitch Deck Builder", "Gerador de Slides e Apresentações Profissionais em Segundos", "Europa", "Europa (Alemanha) 🇩🇪", "Ferramentas & Micro-SaaS", "recorrencia", "Transforma tópicos ou documentos de texto em apresentações visuais prontas para exportar em PPTX ou PDF.", "Forte procura entre professores, palestrantes, consultores e executivos.", "Palestrantes, professores, consultores e estudantes.", "Google Trends DE", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Slides Rápidos • Exporta PPTX", "https://images.unsplash.com/photo-1557804506-669a67965ba0?auto=format&fit=crop&w=800&q=80", 0, 94, "https://trends.google.com/trends/explore?geo=DE&q=AI%20Presentation%20Maker", "https://www.google.com/search?q=AI+Presentation+Generator", "https://www.google.com/search?q=AI+Presentation+Generator", "https://kiwify.com.br", now_str),
            ("Travel Itinerary & Budget Planner Notion", "Planejador Completo de Viagens Internacionais, Roteiros e Câmbio", "Europa", "Europa (Itália) 🇮🇹", "Templates & Planilhas", "ticket_baixo", "Checklist de documentos, reservas, roteiro dia a dia e controle de gastos em múltiplas moedas.", "Alta procura antes de férias escolares, feriados prolongados e viagens internacionais.", "Viajantes, casais, famílias e nômades digitais.", "Google Trends IT", "A partir de", "R$ 39", "★ 4.8 • Multi-moeda • Acesso no celular", "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=800&q=80", 0, 90, "https://trends.google.com/trends/explore?geo=IT&q=Notion%20Travel%20Planner", "https://www.notion.so/templates/search?query=travel+planner", "https://www.notion.so/templates/search?query=travel+planner", "https://hotmart.com", now_str),
            ("Digital Product Launch Blueprint EU", "Guia Passo a Passo para Criar e Vender Templates Digitais na Europa", "Europa", "Europa (Reino Unido) 🇬🇧", "E-books & Guias Práticos", "ticket_baixo", "Manual prático ensinando validação de nicho, criação de ativos digitais e vendas automáticas no Gumroad/Etsy.", "Alta demanda entre criadores europeus buscando renda passiva com produtos digitais.", "Designers, criadores digitais e empreendedores solo.", "Google Trends UK", "A partir de", "R$ 49", "★ 4.8 • Renda Passiva • Passo a passo", "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=800&q=80", 0, 90, "https://trends.google.com/trends/explore?geo=GB&q=How%20to%20sell%20Notion%20templates", "https://hotmart.com/pt-br/marketplace/produtos?q=vender+templates+digitais", "https://hotmart.com/pt-br/marketplace/produtos?q=vender+templates+digitais", "https://hotmart.com", now_str),
            ("AI Background Remover & Product Studio", "Estúdio Fotográfico com IA para Fotos Profissionais de Produtos", "Europa", "Europa (França) 🇫🇷", "Ferramentas & Micro-SaaS", "recorrencia", "Remove fundos e gera cenários de estúdio realistas em segundos para anúncios e catálogos online.", "Economiza ensaios fotográficos caros para lojistas e anunciantes.", "Lojistas virtuais, social media e gestores de tráfego.", "Google Trends FR", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Studio IA • 100% Online", "https://images.unsplash.com/photo-1542744173-8e7e53415bb0?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com/trends/explore?geo=FR&q=AI%20Product%20Photography", "https://www.google.com/search?q=AI+Product+Photo+Studio", "https://www.google.com/search?q=AI+Product+Photo+Studio", "https://kiwify.com.br", now_str),
            ("Personal Knowledge & Zettelkasten System", "Sistema de Notas Inteligentes & Segundo Cérebro para Pesquisadores", "Europa", "Europa (Alemanha) 🇩🇪", "Templates & Planilhas", "ticket_baixo", "Estrutura interligada para resumir livros, artigos científicos e ideias sem perder nenhuma referência.", "Muito popular entre acadêmicos, escritores e profissionais de saúde na Alemanha.", "Pesquisadores, professores, escritores e estudantes.", "Google Trends DE", "A partir de", "R$ 44", "★ 4.8 • Método Zettelkasten • Notion/Obsidian", "https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?auto=format&fit=crop&w=800&q=80", 0, 89, "https://trends.google.com/trends/explore?geo=DE&q=Zettelkasten%20Notion%20Template", "https://www.notion.so/templates/search?query=zettelkasten", "https://www.notion.so/templates/search?query=zettelkasten", "https://hotmart.com", now_str),

            # AMÉRICA DO SUL (10 ATIVOS DIGITAIS)
            ("Sistema Gestión Clínicas & Turnos AR", "Sistema Inteligente de Agendamento & Gestão de Clínicas", "América do Sul", "Argentina 🇦🇷", "Templates & Planilhas", "acesso_imediato", "Planilha/sistema automatizado de controle de pacientes, prontuário, agendas e faturamento recorrente.", "Forte adoção por clínicas e consultórios buscando reduzir faltas e organizar o caixa.", "Fisioterapeutas, dentistas, psicólogos e clínicas de estética.", "Google Trends AR", "A partir de", "R$ 67", "★ 4.9 • Top LATAM • Acesso imediato", "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?auto=format&fit=crop&w=800&q=80", 0, 95, "https://trends.google.com/trends/explore?geo=AR&q=gestion%20turnos%20clinicas", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+gestao+clinica", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+gestao+clinica", "https://kiwify.com.br", now_str),
            ("Curso E-commerce & Produtos Digitais LATAM CO", "Método de Vendas de Infoprodutos e Afiliação para América Latina", "América do Sul", "Colômbia 🇨🇴", "Cursos & IA", "acesso_imediato", "Treinamento focado em operação 100% digital, tráfego direto e monetização em dólar e real.", "Forte interesse de iniciantes buscando renda extra online sem estoque físico.", "Empreendedores iniciantes e afiliados digitais.", "Google Trends CO", "Modalidade", "ACESSO COMPLETO", "★ 4.8 • Top CO • 100% Digital", "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com/trends/explore?geo=CO&q=curso%20productos%20digitales", "https://hotmart.com/pt-br/marketplace/produtos?q=produtos+digitais", "https://hotmart.com/pt-br/marketplace/produtos?q=produtos+digitais", "https://hotmart.com", now_str),
            ("Plantilla Finanzas & Inversiones CL", "Planilha Automatizada de Fluxo de Caixa, Dívidas e Metas", "América do Sul", "Chile 🇨🇱", "Templates & Planilhas", "ticket_baixo", "Modelo financeiro limpo com gráficos automáticos de receitas, despesas fixas e reserva de emergência.", "Alta procura por organização financeira pessoal e de pequenos prestadores de serviço.", "Autônomos, assalariados e famílias.", "Google Trends CL", "A partir de", "R$ 39", "★ 4.8 • Top CL • Entrega imediata", "https://images.unsplash.com/photo-1543286386-713bdd548da4?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com/trends/explore?geo=CL&q=plantilla%20finanzas", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+fluxo+de+caixa", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+fluxo+de+caixa", "https://kiwify.com.br", now_str),
            ("Guia Negócios Digitais & IA para Profissionais UY", "Manual Prático de Posicionamento Digital & Vendas com IA", "América do Sul", "Uruguai 🇺🇾", "E-books & Guias Práticos", "ticket_baixo", "Roteiro prático para profissionais liberais transformarem conhecimento técnico em produtos digitais escaláveis.", "Crescente demanda por monetização de conhecimento especializado na América do Sul.", "Consultores, profissionais da saúde, educadores e especialistas.", "Google Trends UY", "A partir de", "R$ 49", "★ 4.9 • Top UY • Passo a passo", "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com/trends/explore?geo=UY&q=negocios%20digitales%20ia", "https://hotmart.com/pt-br/marketplace/produtos?q=negocios+digitais+ia", "https://hotmart.com/pt-br/marketplace/produtos?q=negocios+digitais+ia", "https://kiwify.com.br", now_str),
            ("Plantilla Control de Inventario & Ventas AR", "Dashboard Comercial de Vendas, Margem e Giro de Produtos", "América do Sul", "Argentina 🇦🇷", "Templates & Planilhas", "ticket_baixo", "Planilha automatizada com alertas de reposição, curva ABC e apuração de lucro líquido mensal.", "Muito buscada por pequenos comerciantes na América Latina migrando do caderno para o digital.", "Comerciantes, lojistas e gestores administrativos.", "Google Trends AR", "A partir de", "R$ 45", "★ 4.8 • Excel & Sheets • Entrega imediata", "https://images.unsplash.com/photo-1460925895917-afdab827c52f?auto=format&fit=crop&w=800&q=80", 0, 90, "https://trends.google.com/trends/explore?geo=AR&q=plantilla%20control%20ventas%20excel", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+controle+vendas", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+controle+vendas", "https://kiwify.com.br", now_str),
            ("Curso Marketing Digital & WhatsApp Ventas CO", "Formação de Fechamento de Vendas pelo WhatsApp & Instagram", "América do Sul", "Colômbia 🇨🇴", "Cursos & IA", "acesso_imediato", "Scripts prontos de atendimento, funis de mensagens e técnicas de conversão rápida pelo celular.", "O WhatsApp é o principal canal de fechamento comercial em toda a América do Sul.", "Vendedores, consultores, clínicas e negócios locais.", "Google Trends CO", "A partir de", "R$ 59", "★ 4.9 • Scripts Prontos • Acesso imediato", "https://images.unsplash.com/photo-1611162617474-5b21e879e113?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com/trends/explore?geo=CO&q=curso%20ventas%20whatsapp", "https://hotmart.com/pt-br/marketplace/produtos?q=vendas+whatsapp", "https://hotmart.com/pt-br/marketplace/produtos?q=vendas+whatsapp", "https://hotmart.com", now_str),
            ("Plantilla Presupuesto Obra & Arquitectura CL", "Planilha de Orçamento de Obras, Materiais e Cronograma Físico", "América do Sul", "Chile 🇨🇱", "Templates & Planilhas", "ticket_baixo", "Calcula automaticamente custos por etapa de reforma/construção, mão de obra e cronograma Gantt.", "Alta procura entre engenheiros, arquitetos e proprietários em reforma.", "Engenheiros civis, arquitetos, mestres de obra e proprietários.", "Google Trends CL", "A partir de", "R$ 57", "★ 4.9 • Gráfico Gantt • Excel & Sheets", "https://images.unsplash.com/photo-1503387762-592deb58ef4e?auto=format&fit=crop&w=800&q=80", 0, 90, "https://trends.google.com/trends/explore?geo=CL&q=plantilla%20presupuesto%20obra", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+orcamento+obra", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+orcamento+obra", "https://kiwify.com.br", now_str),
            ("Pack Prompts IA para Educación y Docentes PE", "Biblioteca de Prompts de IA para Professores & Criação de Aulas", "América do Sul", "Peru 🇵🇪", "E-books & Guias Práticos", "ticket_baixo", "Comandos prontos para elaborar planos de aula, provas, rubricas de avaliação e materiais didáticos.", "Forte adoção por professores escolares e universitários na América Latina.", "Professores, coordenadores pedagógicos e tutores.", "Google Trends PE", "A partir de", "R$ 35", "★ 4.9 • Educação & IA • Cópia imediata", "https://images.unsplash.com/photo-1509062522246-3755977927d7?auto=format&fit=crop&w=800&q=80", 0, 90, "https://trends.google.com/trends/explore?geo=PE&q=prompts%20ia%20profesores", "https://hotmart.com/pt-br/marketplace/produtos?q=prompts+professores", "https://hotmart.com/pt-br/marketplace/produtos?q=prompts+professores", "https://kiwify.com.br", now_str),
            ("Sistema Gestión Gimnasios & Entrenadores AR", "Planilha & Painel de Controle de Alunos, Mensalidades e Treinos", "América do Sul", "Argentina 🇦🇷", "Templates & Planilhas", "ticket_baixo", "Controle de vencimentos de planos, avaliação física e fichas de treino personalizadas em um só arquivo.", "Ideal para estúdios, boxes e personal trainers que querem eliminar inadimplência.", "Personal trainers, donos de estúdios e fisioterapeutas esportivos.", "Google Trends AR", "A partir de", "R$ 49", "★ 4.9 • Fitness & Gestão • Sem mensalidade", "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com/trends/explore?geo=AR&q=plantilla%20gestion%20gimnasio", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+personal+trainer", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+personal+trainer", "https://kiwify.com.br", now_str),
            ("Guía Automatización con IA para PyMEs UY", "Manual de Implementação de IA em Pequenas e Médias Empresas", "América do Sul", "Uruguai 🇺🇾", "E-books & Guias Práticos", "ticket_baixo", "Roteiro prático mostrando ferramentas acessíveis de IA para atendimento, financeiro e marketing de PMEs.", "Alta busca por empresários sul-americanos querendo modernizar processos sem gastar muito.", "Donos de pequenas empresas, gerentes e consultores.", "Google Trends UY", "A partir de", "R$ 47", "★ 4.8 • Guia Executivo • Acesso imediato", "https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=800&q=80", 0, 89, "https://trends.google.com/trends/explore?geo=UY&q=automatizacion%20ia%20pymes", "https://hotmart.com/pt-br/marketplace/produtos?q=ia+para+empresas", "https://hotmart.com/pt-br/marketplace/produtos?q=ia+para+empresas", "https://hotmart.com", now_str)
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

# --- MOTOR DE VARREDURA 100% PRODUTOS DIGITAIS ---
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
        return any(w in t for w in ["template", "plantilla", "planilha", "notion", "sheet", "sheets", "excel", "tracker", "dashboard", "sistema", "canva", "power bi"])
    if nicho == "saas":
        return any(w in t for w in ["app", "saas", "software", "tool", "ferramenta", "herramienta", "plugin", "extension", "ai", "ia", "generator", "gerador"])
    if nicho == "ebooks":
        return any(w in t for w in ["ebook", "e-book", "guia", "guide", "playbook", "manual", "prompt", "prompts"])

    return any(w in t for w in DIGITAL_KEYWORDS)

def classify_digital_format(term):
    t = term.lower()
    if any(k in t for k in ["template", "plantilla", "planilha", "notion", "sheet", "sheets", "excel", "dashboard", "tracker", "canva", "crm"]):
        return "Templates & Planilhas"
    if any(k in t for k in ["saas", "app", "software", "tool", "ferramenta", "herramienta", "plugin", "extension", "extensao", "generator", "gerador"]):
        return "Ferramentas & Micro-SaaS"
    if any(k in t for k in ["ebook", "e-book", "guia", "guide", "playbook", "manual", "prompt", "prompts"]):
        return "E-books & Guias Práticos"
    return "Cursos & IA"

def build_digital_marketplace_url(fmt, term_origin, term_br):
    if fmt == "Templates & Planilhas":
        return f"https://www.notion.so/templates/search?query={requests.utils.quote(term_origin)}"
    if fmt == "Ferramentas & Micro-SaaS":
        return f"https://www.producthunt.com/search?q={requests.utils.quote(term_origin)}"
    return f"https://hotmart.com/pt-br/marketplace/produtos?q={requests.utils.quote(term_br)}"

def fetch_google_trends_rss(geo_code):
    terms = []
    try:
        url = f"https://trends.google.com/trending/rss?geo={geo_code}"
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        if resp.status_code == 200:
            root = ET.fromstring(resp.content)
            for item in root.findall(".//item/title"):
                if item.text:
                    terms.append(item.text.strip())
    except Exception:
        pass
    return terms

def fetch_native_autocomplete(gl, hl, prefixes):
    suggestions = []
    for p in prefixes:
        try:
            url = f"https://suggestqueries.google.com/complete/search?client=firefox&hl={hl}&gl={gl}&q={requests.utils.quote(p)}"
            resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                if len(data) > 1:
                    for s in data[1][:8]:
                        suggestions.append(s.strip())
        except Exception:
            continue
    return suggestions

def fetch_product_hunt_us():
    items = []
    try:
        url = "https://www.producthunt.com/feed"
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        if resp.status_code == 200:
            root = ET.fromstring(resp.content)
            for entry in root.findall(".//{http://www.w3.org/2005/Atom}entry")[:18]:
                title_el = entry.find("{http://www.w3.org/2005/Atom}title")
                if title_el is not None and title_el.text:
                    items.append(title_el.text.strip())
    except Exception:
        pass
    return items

def fetch_reddit_digital_opportunities():
    subreddits = ["SideProject", "ProductivityApps", "Notion", "ChatGPTPro", "SaaS", "n8n", "Excel"]
    found = []
    headers = {"User-Agent": "Mozilla/5.0 (compatible; FaroGlobalDigitalBot/3.0)"}
    for sub in subreddits:
        try:
            url = f"https://www.reddit.com/r/{sub}/top.json?t=day&limit=6"
            resp = requests.get(url, headers=headers, timeout=8)
            if resp.status_code == 200:
                posts = resp.json().get("data", {}).get("children", [])
                for post in posts:
                    title = post.get("data", {}).get("title", "").strip()
                    if 8 <= len(title) <= 90:
                        found.append(title)
        except Exception:
            continue
    return found

def save_digital_opportunity(c, conn, term_origin, term_br, continent, region_label, source_name, geo_code="US"):
    if not is_digital_opportunity(term_origin) or not is_digital_opportunity(term_br):
        return

    fmt = classify_digital_format(term_br)
    if fmt == "Ferramentas & Micro-SaaS":
        offer_tag = "recorrencia"
        price_prefix = "Modalidade"
        price_value = "PLANO GRÁTIS + PRO"
    elif fmt in ("Templates & Planilhas", "E-books & Guias Práticos"):
        offer_tag = "ticket_baixo"
        price_prefix = "A partir de"
        price_value = "R$ 47"
    else:
        offer_tag = "acesso_imediato"
        price_prefix = "Modalidade"
        price_value = "ACESSO IMEDIATO"

    social_proof = "★ 4.9 • 100% Digital • Entrega Imediata"
    desc = f"Ativo digital captado ao vivo via {source_name} ({region_label}) com alta demanda e entrega 100% online." if geo_code != "BR" else f"Produto digital em alta captado via {source_name} com entrega imediata."
    why = f"Tendência digital validada em {region_label} via {source_name}, sem estoque e com margem escalável."
    audience = "Empreendedores digitais, profissionais remotos, criadores e estudantes."
    img_url = DEFAULT_IMAGES.get(fmt)
    trend_url = f"https://trends.google.com/trends/explore?geo={geo_code}&q={requests.utils.quote(term_origin)}"
    mkt_url = build_digital_marketplace_url(fmt, term_origin, term_br)
    gap_score = 96 if geo_code in ("US", "GB", "DE") else 93

    try:
        c.execute('''
            INSERT INTO opportunities (
                term_origin, term_br, continent, region, format_type, offer_tag, description,
                why_trending, target_audience, source_name, price_prefix, price_value, social_proof,
                image_url, is_featured, gap_score, trend_source_url, br_market_url, supplier_url, affiliate_url, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (term_origin, term_br, continent, region_label, fmt, offer_tag, desc, why, audience, source_name, price_prefix, price_value, social_proof, img_url, 0, gap_score, trend_url, mkt_url, mkt_url, mkt_url, datetime.now().strftime("%d/%m/%Y %H:%M")))
        conn.commit()
    except sqlite3.IntegrityError:
        pass

def run_radar_cycle(nicho="geral"):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    translator = GoogleTranslator(source='auto', target='pt')

    br_prefixes = [
        "melhor curso de ia ",
        "ferramenta de ia para ",
        "planilha automatica de ",
        "template notion para ",
        "ebook guia pratico de ",
        "prompts chatgpt para ",
        "pack canva editavel ",
        "automacao n8n para "
    ]
    for term in fetch_google_trends_rss("BR") + fetch_native_autocomplete("br", "pt-BR", br_prefixes):
        if is_digital_opportunity(term, nicho):
            save_digital_opportunity(c, conn, term, term.title(), "Brasil", "Brasil 🇧🇷", "Radar Digital BR", "BR")

    if nicho == "brasil":
        conn.close()
        return

    intl_configs = [
        ("US", "us", "en", "Estados Unidos", "Estados Unidos 🇺🇸", ["best ai tool for ", "best notion template for ", "ai automation course ", "chatgpt prompts for ", "micro saas for ", "excel dashboard template "]),
        ("GB", "gb", "en-GB", "Europa", "Europa (Reino Unido) 🇬🇧", ["best ai workflow ", "notion system template ", "micro saas tool ", "ai productivity app "]),
        ("DE", "de", "de", "Europa", "Europa (Alemanha) 🇩🇪", ["beste ki tool ", "notion vorlage ", "ki kurs ", "excel vorlage "]),
        ("FR", "fr", "fr", "Europa", "Europa (França) 🇫🇷", ["meilleur outil ia ", "modele notion ", "formation ia "]),
        ("ES", "es", "es", "Europa", "Europa (Espanha) 🇪🇸", ["mejor herramienta ia ", "plantilla notion ", "curso inteligencia artificial "]),
        ("AR", "ar", "es-419", "América do Sul", "Argentina 🇦🇷", ["mejor curso de ia ", "plantilla excel ", "herramienta ia ", "plantilla notion "]),
        ("CL", "cl", "es-419", "América do Sul", "Chile 🇨🇱", ["curso de ia ", "plantilla notion ", "plantilla finanzas "]),
        ("CO", "co", "es-419", "América do Sul", "Colômbia 🇨🇴", ["curso productos digitales ", "herramienta ia ", "plantilla automatizada "])
    ]

    for geo, gl, hl, continent, region_label, prefixes in intl_configs:
        raw_terms = fetch_google_trends_rss(geo) + fetch_native_autocomplete(gl, hl, prefixes)
        for term in raw_terms:
            if not is_digital_opportunity(term, nicho):
                continue
            try:
                term_br = translator.translate(term).title()
                save_digital_opportunity(c, conn, term, term_br, continent, region_label, f"Radar Digital {geo}", geo)
                time.sleep(0.3)
            except Exception:
                continue

    if nicho in ("geral", "ia", "saas"):
        for ph_item in fetch_product_hunt_us():
            try:
                term_br = translator.translate(ph_item)
                save_digital_opportunity(c, conn, ph_item, term_br, "Estados Unidos", "Estados Unidos 🇺🇸", "Product Hunt US", "US")
                time.sleep(0.3)
            except Exception:
                continue

    for rd_item in fetch_reddit_digital_opportunities():
        if is_digital_opportunity(rd_item, nicho):
            try:
                term_br = translator.translate(rd_item)
                save_digital_opportunity(c, conn, rd_item, term_br, "Estados Unidos", "Estados Unidos 🇺🇸", "Comunidades Digitais US/EU", "US")
                time.sleep(0.3)
            except Exception:
                continue

    conn.close()

# --- LOGO VETORIAL OFICIAL FARO GLOBAL ---
LOGO_SVG = """
<svg width="58" height="58" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" class="mx-auto">
    <defs>
        <linearGradient id="fgGrad" x1="15" y1="85" x2="85" y2="15" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stop-color="#0088FF"/>
            <stop offset="100%" stop-color="#10B981"/>
        </linearGradient>
    </defs>
    <circle cx="50" cy="50" r="30" stroke="url(#fgGrad)" stroke-width="4.5"/>
    <ellipse cx="50" cy="50" rx="14" ry="30" stroke="url(#fgGrad)" stroke-width="3"/>
    <line x1="20" y1="50" x2="80" y2="50" stroke="url(#fgGrad)" stroke-width="3"/>
    <polygon points="50,12 54,46 88,50 54,54 50,88 46,54 12,50 46,46" fill="url(#fgGrad)" opacity="0.25"/>
    <polygon points="73,27 54,54 27,73 46,46" fill="url(#fgGrad)"/>
    <circle cx="50" cy="50" r="4.5" fill="#FFFFFF"/>
    <path d="M68 18 A18 18 0 0 1 82 32" stroke="#10B981" stroke-width="4" stroke-linecap="round"/>
    <path d="M72 10 A26 26 0 0 1 90 28" stroke="#0088FF" stroke-width="4" stroke-linecap="round"/>
</svg>
"""

# --- 1. VITRINE PÚBLICA 100% PRODUTOS DIGITAIS ---
PUBLIC_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Faro Global • Radar de Produtos Digitais & IA</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-50 text-slate-900 font-sans antialiased">
    <nav class="pt-5 px-4 flex justify-center">
        <div class="bg-white/95 backdrop-blur border border-slate-200 shadow-sm rounded-full px-5 py-2 flex items-center gap-4 text-xs font-semibold">
            <span class="text-emerald-600 flex items-center gap-1.5"><span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span> 100% Produtos Digitais</span>
            <span class="text-slate-300">|</span>
            <a href="#destaques" class="text-slate-700 hover:text-emerald-600 transition">Top Destaques</a>
            <span class="text-slate-300">|</span>
            <a href="#vitrine" class="text-slate-700 hover:text-emerald-600 transition">Catálogo Digital</a>
            <span class="text-slate-300">|</span>
            <a href="/admin" class="text-[#0A2540] hover:text-emerald-600 font-bold transition">Painel Admin</a>
        </div>
    </nav>

    <header class="max-w-5xl mx-auto px-4 pt-10 pb-8 text-center">
        __LOGO_SVG__
        <h1 class="mt-3 text-3xl md:text-5xl font-black tracking-tight">
            <span class="text-[#0A2540]">FARO</span> <span class="text-emerald-500">GLOBAL</span>
        </h1>
        <p class="text-[11px] font-bold tracking-[0.22em] text-[#0A2540] uppercase mt-1">Radar de Ativos Digitais, IA & Templates</p>
        <p class="mt-4 text-slate-600 text-sm md:text-base max-w-2xl mx-auto leading-relaxed">
            Descubra os <strong>cursos de IA, templates Notion, planilhas automáticas e micro-SaaS</strong> mais validados no <strong>Brasil</strong>, <strong>EUA</strong>, <strong>Europa</strong> e <strong>América do Sul</strong>. Sem estoque, sem frete e com acesso imediato.
        </p>

        <div id="vitrine" class="mt-8 max-w-3xl mx-auto space-y-3.5">
            <input type="text" id="searchInput" onkeyup="filterCards()" placeholder="🔍 Buscar curso de IA, template Notion, planilha, SaaS ou guia..." class="w-full bg-white border border-slate-300 rounded-2xl px-5 py-3.5 text-sm shadow-sm focus:outline-none focus:border-emerald-500">

            <div class="flex flex-wrap justify-center gap-2 text-xs font-bold">
                <button onclick="setContinent('ALL', this)" class="cont-btn bg-[#0A2540] text-white px-4 py-2 rounded-full transition">🌍 Todos os Mercados</button>
                <button onclick="setContinent('Brasil', this)" class="cont-btn bg-emerald-50 text-emerald-800 border border-emerald-300 hover:bg-emerald-100 px-4 py-2 rounded-full transition">🇧🇷 Brasil</button>
                <button onclick="setContinent('Estados Unidos', this)" class="cont-btn bg-white text-slate-600 border border-slate-200 hover:border-slate-400 px-4 py-2 rounded-full transition">🇺🇸 Estados Unidos</button>
                <button onclick="setContinent('Europa', this)" class="cont-btn bg-white text-slate-600 border border-slate-200 hover:border-slate-400 px-4 py-2 rounded-full transition">🇪🇺 Europa</button>
                <button onclick="setContinent('América do Sul', this)" class="cont-btn bg-white text-slate-600 border border-slate-200 hover:border-slate-400 px-4 py-2 rounded-full transition">🌎 América do Sul</button>
            </div>

            <div class="flex flex-wrap justify-center gap-2 text-xs font-semibold">
                <button onclick="setCategory('ALL', this)" class="cat-btn bg-slate-800 text-white px-3.5 py-1.5 rounded-full transition">Todos os Formatos Digitais</button>
                <button onclick="setCategory('Cursos & IA', this)" class="cat-btn bg-white text-slate-600 border border-slate-200 hover:border-slate-400 px-3.5 py-1.5 rounded-full transition">🤖 Cursos & IA</button>
                <button onclick="setCategory('Templates & Planilhas', this)" class="cat-btn bg-white text-slate-600 border border-slate-200 hover:border-slate-400 px-3.5 py-1.5 rounded-full transition">📊 Templates & Planilhas</button>
                <button onclick="setCategory('Ferramentas & Micro-SaaS', this)" class="cat-btn bg-white text-slate-600 border border-slate-200 hover:border-slate-400 px-3.5 py-1.5 rounded-full transition">⚡ Ferramentas & Micro-SaaS</button>
                <button onclick="setCategory('E-books & Guias Práticos', this)" class="cat-btn bg-white text-slate-600 border border-slate-200 hover:border-slate-400 px-3.5 py-1.5 rounded-full transition">📚 E-books & Guias</button>
            </div>

            <div class="flex flex-wrap justify-center gap-1.5 text-[11px] font-bold pt-1">
                <button onclick="setOffer('ALL', this)" class="offer-btn bg-amber-400 text-slate-950 border border-amber-500 px-3 py-1 rounded-full transition">Todas as Modalidades</button>
                <button onclick="setOffer('ticket_baixo', this)" class="offer-btn bg-white text-slate-600 border border-slate-200 hover:border-amber-400 px-3 py-1 rounded-full transition">💸 Ticket Baixo (Até R$ 67)</button>
                <button onclick="setOffer('acesso_imediato', this)" class="offer-btn bg-white text-slate-600 border border-slate-200 hover:border-amber-400 px-3 py-1 rounded-full transition">⚡ Acesso Vitalício / Imediato</button>
                <button onclick="setOffer('recorrencia', this)" class="offer-btn bg-white text-slate-600 border border-slate-200 hover:border-amber-400 px-3 py-1 rounded-full transition">🔄 SaaS & Assinatura</button>
            </div>
        </div>
    </header>

    <section id="destaques" class="max-w-5xl mx-auto px-4 mb-10">
        <div class="text-center mb-5">
            <span class="bg-amber-300 text-slate-950 text-[11px] font-black uppercase tracking-wider px-3.5 py-1 rounded-full shadow-sm">🔥 Top 3 Ativos Digitais da Semana</span>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            {% for item in featured_items %}
            <div class="bg-white border-2 border-amber-400 rounded-2xl overflow-hidden shadow-md hover:shadow-lg transition flex flex-col justify-between text-center">
                <div>
                    <div class="relative h-40 w-full bg-slate-200 overflow-hidden">
                        <img src="{{ item[14] }}" alt="{{ item[2] }}" onerror="this.src='https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=800&q=80'" class="w-full h-full object-cover">
                        <span class="absolute top-2.5 left-2.5 bg-amber-400 text-slate-950 text-[10px] font-black uppercase px-2.5 py-1 rounded-full shadow">🔥 Top 3</span>
                        <span class="absolute top-2.5 right-2.5 bg-slate-90
