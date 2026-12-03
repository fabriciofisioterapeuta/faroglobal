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
DB_PATH = "faroglobal_digital_v9.db"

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
            # TOP 3 DESTAQUES
            ("AI Workflow Automation Course", "Curso Completo de Automação com IA (Sem Código)", "Estados Unidos", "Estados Unidos 🇺🇸", "Cursos & IA", "acesso_imediato", "Treinamento prático para automatizar atendimento, prospecção e vendas usando agentes de IA no n8n e Make.", "Explosão de buscas nos EUA por fluxos de automação empresarial com baixa concorrência em português.", "Empreendedores digitais, gestores de tráfego e agências.", "Google Trends US", "Modalidade", "ACESSO VITALÍCIO", "★ 4.9 • Validado nos EUA • Entrega imediata", "https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=800&q=80", 1, 99, "https://trends.google.com/trends/explore?geo=US&q=AI%20Workflow%20Automation", "https://hotmart.com/pt-br/marketplace/produtos?q=automacao+ia", "https://hotmart.com/pt-br/marketplace/produtos?q=automacao+ia", "https://kiwify.com.br", now_str),
            ("Notion Second Brain 2026 System", "Sistema Segundo Cérebro no Notion (Gestão Total)", "Europa", "Europa (Reino Unido) 🇬🇧", "Templates & Planilhas", "ticket_baixo", "Template completo de gestão de projetos, finanças, hábitos e metas pessoais pronto para duplicar com 1 clique.", "Margem de 100%, custo zero de entrega e altíssima conversão.", "Estudantes universitários, freelancers, criadores e gestores.", "Google Trends UK", "A partir de", "R$ 47", "★ 4.9 • Entrega imediata • Modelo Notion", "https://images.unsplash.com/photo-1484480974693-6ca0a78fb36b?auto=format&fit=crop&w=800&q=80", 1, 98, "https://trends.google.com/trends/explore?geo=GB&q=Notion%20Second%20Brain", "https://hotmart.com/pt-br/marketplace/produtos?q=template+notion", "https://www.notion.so/templates/search?query=second+brain", "https://hotmart.com", now_str),
            ("AI Video Dubbing & Avatar Studio", "Ferramenta SaaS de Dublagem & Vídeos com Avatares de IA", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Plataforma web que traduz e dubla vídeos com sincronia labial perfeita em dezenas de idiomas em segundos.", "Forte adoção por criadores de conteúdo e canais dark.", "YouTubers, afiliados, social media e professores online.", "Product Hunt US", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Viral EUA • 100% Online", "https://images.unsplash.com/photo-1633356122544-f134324a6cee?auto=format&fit=crop&w=800&q=80", 1, 97, "https://trends.google.com/trends/explore?geo=US&q=AI%20Video%20Dubbing", "https://www.google.com/search?q=AI+Video+Dubbing+Tool", "https://www.google.com/search?q=AI+Video+Dubbing+Tool", "https://kiwify.com.br", now_str),

            # BRASIL
            ("Curso Automação WhatsApp & IA BR", "Formação Prática de IA & Automação Comercial no WhatsApp", "Brasil", "Brasil 🇧🇷", "Cursos & IA", "acesso_imediato", "Treinamento passo a passo para montar atendentes virtuais no WhatsApp que qualificam leads e fecham vendas 24h.", "Demanda crescente em clínicas, escritórios e negócios locais.", "Donos de negócios locais, clínicas e gestores.", "Google Autocomplete BR", "Modalidade", "ACESSO IMEDIATO", "★ 4.9 • Hotmart/Kiwify • Passo a passo", "https://images.unsplash.com/photo-1611162617474-5b21e879e113?auto=format&fit=crop&w=800&q=80", 0, 96, "https://trends.google.com.br/trends/explore?geo=BR&q=Automacao%20WhatsApp%20IA", "https://hotmart.com/pt-br/marketplace/produtos?q=automacao+whatsapp+ia", "https://hotmart.com/pt-br/marketplace/produtos?q=automacao+whatsapp+ia", "https://kiwify.com.br", now_str),
            ("Planilha Controle Financeiro 2026 BR", "Planilha Automática de Finanças Pessoais & Investimentos", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Dashboard pronto em Excel e Google Sheets com gráficos automáticos para organizar orçamento, dívidas e metas.", "Ticket acessível e altíssima conversão mensal.", "Assalariados, autônomos, casais e investidores iniciantes.", "Google Autocomplete BR", "A partir de", "R$ 37", "★ 4.9 • Entrega imediata • Excel & Sheets", "https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&fit=crop&w=800&q=80", 0, 95, "https://trends.google.com.br/trends/explore?geo=BR&q=Planilha%20Controle%20Financeiro", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+controle+financeiro", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+controle+financeiro", "https://kiwify.com.br", now_str),
            ("Pack 500 Prompts ChatGPT & Claude BR", "Biblioteca de 500 Prompts Profissionais para Negócios & Marketing", "Brasil", "Brasil 🇧🇷", "E-books & Guias Práticos", "ticket_baixo", "Coleção organizada de comandos prontos para copiar e colar na criação de anúncios, roteiros, e-mails e contratos.", "Compra por impulso de altíssima margem e utilidade imediata.", "Social media, copywriters, advogados, médicos e empreendedores.", "Google Trends BR", "A partir de", "R$ 29", "★ 4.8 • Cópia imediata • Uso vitalício", "https://images.unsplash.com/photo-1620712943543-bcc4688e7485?auto=format&fit=crop&w=800&q=80", 0, 94, "https://trends.google.com.br/trends/explore?geo=BR&q=Prompts%20ChatGPT", "https://hotmart.com/pt-br/marketplace/produtos?q=prompts+chatgpt", "https://hotmart.com/pt-br/marketplace/produtos?q=prompts+chatgpt", "https://kiwify.com.br", now_str),
            ("Planilha Precificação & Fluxo MEI", "Sistema em Planilha de Precificação, Custos e Fluxo de Caixa MEI", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Ferramenta pronta para pequenos prestadores de serviço e lojistas calcularem margem real e imposto sem erro.", "Mais de 15 milhões de MEIs ativos no Brasil.", "Microempreendedores individuais e autônomos.", "Google Autocomplete BR", "A partir de", "R$ 47", "★ 4.9 • Sem mensalidade • Excel & Sheets", "https://images.unsplash.com/photo-1460925895917-afdab827c52f?auto=format&fit=crop&w=800&q=80", 0, 93, "https://trends.google.com.br/trends/explore?geo=BR&q=Planilha%20Fluxo%20de%20Caixa%20MEI", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+mei", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+mei", "https://kiwify.com.br", now_str),
            ("Guia Prático Tráfego Pago com IA", "Playbook Completo de Anúncios no Meta Ads & Google Ads com IA", "Brasil", "Brasil 🇧🇷", "E-books & Guias Práticos", "ticket_baixo", "Manual direto ao ponto mostrando como criar criativos, públicos e campanhas lucrativas usando inteligência artificial.", "Alta procura por donos de negócios que querem anunciar sozinhos.", "Comerciantes e profissionais liberais.", "Google Trends BR", "A partir de", "R$ 57", "★ 4.8 • Leitura rápida • Acesso imediato", "https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com.br/trends/explore?geo=BR&q=Trafego%20Pago%20IA", "https://hotmart.com/pt-br/marketplace/produtos?q=trafego+pago+ia", "https://hotmart.com/pt-br/marketplace/produtos?q=trafego+pago+ia", "https://hotmart.com", now_str),
            ("Pack Templates Canva Editáveis Pro BR", "Pacote com +300 Artes Editáveis no Canva para Redes Sociais", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Modelos prontos para posts, carrosséis, stories e capas de Reels em diversos nichos profissionais.", "Funciona até na versão gratuita do Canva.", "Social media, clínicas, corretores e personal trainers.", "Google Autocomplete BR", "A partir de", "R$ 37", "★ 4.9 • Canva Grátis • Uso imediato", "https://images.unsplash.com/photo-1611162616305-c69b3fa7fbe0?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com.br/trends/explore?geo=BR&q=Pack%20Canva%20Editavel", "https://hotmart.com/pt-br/marketplace/produtos?q=pack+canva", "https://hotmart.com/pt-br/marketplace/produtos?q=pack+canva", "https://kiwify.com.br", now_str),
            ("Planilha Gestão de Treinos & Corrida BR", "Planilha Inteligente de Periodização de Corrida e Musculação", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Calculadora automática de pace, zonas cardíacas, volume semanal de treino e evolução de cargas.", "Boom das assessorias de corrida de rua.", "Corredores amadores, treinadores e atletas.", "Google Autocomplete BR", "A partir de", "R$ 39", "★ 4.9 • Excel & Sheets • Uso imediato", "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com.br/trends/explore?geo=BR&q=Planilha%20Treino%20Corrida", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+treino+corrida", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+treino+corrida", "https://kiwify.com.br", now_str),
            ("Curso Excel & Power BI do Zero ao Dashboard", "Formação Completa em Excel Avançado, Fórmulas e Dashboards BI", "Brasil", "Brasil 🇧🇷", "Cursos & IA", "acesso_imediato", "Curso prático focado em relatórios corporativos automatizados, tabelas dinâmicas e indicadores visuais.", "Alta busca para recolocação profissional.", "Analistas administrativos, estudantes e gestores.", "Google Trends BR", "Modalidade", "ACESSO VITALÍCIO", "★ 4.9 • Certificado • Aulas práticas", "https://images.unsplash.com/photo-1543286386-713bdd548da4?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com.br/trends/explore?geo=BR&q=Curso%20Excel%20Power%20BI", "https://hotmart.com/pt-br/marketplace/produtos?q=curso+excel+power+bi", "https://hotmart.com/pt-br/marketplace/produtos?q=curso+excel+power+bi", "https://hotmart.com", now_str),
            ("CRM Comercial em Notion & Sheets BR", "Funil de Vendas & CRM Pronto para Equipes Comerciais", "Brasil", "Brasil 🇧🇷", "Templates & Planilhas", "ticket_baixo", "Pipeline visual de leads, histórico de follow-up, metas de comissão e taxa de conversão automática.", "Substitui CRMs caros com mensalidade em dólar.", "Vendedores, corretores de imóveis e agências.", "Google Autocomplete BR", "A partir de", "R$ 49", "★ 4.8 • Sem mensalidade • Pronta entrega", "https://images.unsplash.com/photo-1507925921958-8a62f3d1a50d?auto=format&fit=crop&w=800&q=80", 0, 90, "https://trends.google.com.br/trends/explore?geo=BR&q=Planilha%20CRM%20Vendas", "https://hotmart.com/pt-br/marketplace/produtos?q=crm+planilha+notion", "https://hotmart.com/pt-br/marketplace/produtos?q=crm+planilha+notion", "https://kiwify.com.br", now_str),
            ("Kit Contratos & Propostas Comerciais BR", "Pacote de Modelos Editáveis de Contratos, Recibos e Propostas", "Brasil", "Brasil 🇧🇷", "E-books & Guias Práticos", "ticket_baixo", "Documentos prontos em Word e Google Docs para prestação de serviços, parcerias, exclusividade e NDA.", "Evita custos jurídicos iniciais para autônomos e clínicas.", "Prestadores de serviço, freelancers e clínicas.", "Google Autocomplete BR", "A partir de", "R$ 47", "★ 4.9 • Editável Word/Docs • Acesso imediato", "https://images.unsplash.com/photo-1450101499163-c8848c66ca85?auto=format&fit=crop&w=800&q=80", 0, 89, "https://trends.google.com.br/trends/explore?geo=BR&q=Modelos%20Contratos%20Editaveis", "https://hotmart.com/pt-br/marketplace/produtos?q=kit+contratos+editaveis", "https://hotmart.com/pt-br/marketplace/produtos?q=kit+contratos+editaveis", "https://kiwify.com.br", now_str),

            # ESTADOS UNIDOS
            ("Prompt Engineering Masterclass", "Formação Engenharia de Prompts para Produtividade Executiva", "Estados Unidos", "Estados Unidos 🇺🇸", "Cursos & IA", "acesso_imediato", "Metodologia americana estruturada para extrair análises, relatórios e automações complexas de LLMs.", "Alta procura por profissionais buscando ganhar horas por semana.", "Consultores, analistas, gestores e advogados.", "Google Trends US", "A partir de", "R$ 67", "★ 4.9 • Top IA EUA • Acesso imediato", "https://images.unsplash.com/photo-1655720828018-edd2daec9349?auto=format&fit=crop&w=800&q=80", 0, 95, "https://trends.google.com/trends/explore?geo=US&q=Prompt%20Engineering", "https://hotmart.com/pt-br/marketplace/produtos?q=engenharia+de+prompts", "https://hotmart.com/pt-br/marketplace/produtos?q=engenharia+de+prompts", "https://hotmart.com", now_str),
            ("AI Voice Agent & Phone Receptionist SaaS", "Agente de Voz com IA para Atendimento Telefônico e Agendamentos", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Software na nuvem que atende ligações, responde dúvidas e marca horários na agenda automaticamente.", "Tendência número 1 nos EUA para clínicas e imobiliárias.", "Clínicas, imobiliárias e agências.", "Product Hunt US", "Modalidade", "ASSINATURA SAAS", "★ 4.9 • Tendência US • Receita recorrente", "https://images.unsplash.com/photo-1589254065878-42c9da997008?auto=format&fit=crop&w=800&q=80", 0, 96, "https://trends.google.com/trends/explore?geo=US&q=AI%20Voice%20Agent", "https://www.google.com/search?q=AI+Voice+Agent+SaaS", "https://www.google.com/search?q=AI+Voice+Agent+SaaS", "https://kiwify.com.br", now_str),
            ("n8n AI Agents Template Vault US", "Cofre com +100 Fluxos Prontos de Agentes de IA no n8n", "Estados Unidos", "Estados Unidos 🇺🇸", "Templates & Planilhas", "ticket_baixo", "Arquivos JSON prontos para importar no n8n: scraping, atendimento WhatsApp, e-mail e postagens automáticas.", "Explosão de demanda global por automações plug-and-play.", "Gestores de automação, agências de IA e desenvolvedores.", "Reddit n8n US", "A partir de", "R$ 59", "★ 4.9 • Arquivos JSON • Importação rápida", "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=800&q=80", 0, 96, "https://trends.google.com/trends/explore?geo=US&q=n8n%20ai%20agent%20templates", "https://hotmart.com/pt-br/marketplace/produtos?q=templates+n8n", "https://n8n.io/workflows/", "https://kiwify.com.br", now_str),
            ("AI Short-Form Video Clipper SaaS", "Ferramenta de IA que Transforma Vídeos Longos em Cortes Virais", "Estados Unidos", "Estados Unidos 🇺🇸", "Ferramentas & Micro-SaaS", "recorrencia", "Identifica automaticamente os melhores momentos de podcasts/aulas, adiciona legendas dinâmicas e exporta em 9:16.", "Ferramenta indispensável para Reels, TikTok e Shorts.", "Podcasters, criadores de conteúdo e social media.", "Product Hunt US", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Viral Criadores • 100% Web", "https://images.unsplash.com/photo-1536240478700-b869070f9279?auto=format&fit=crop&w=800&q=80", 0, 94, "https://trends.google.com/trends/explore?geo=US&q=AI%20Video%20Clipper", "https://www.google.com/search?q=AI+Video+Clipper+Shorts", "https://www.google.com/search?q=AI+Video+Clipper+Shorts", "https://kiwify.com.br", now_str),
            ("Faceless YouTube Automation Playbook", "Guia Completo de Canais Dark Automatizados com IA", "Estados Unidos", "Estados Unidos 🇺🇸", "E-books & Guias Práticos", "ticket_baixo", "Passo a passo de escolha de nichos lucrativos em dólar, roteiros com IA, narração neural e monetização.", "Muito procurado para monetizar em dólar sem aparecer.", "Afiliados e criadores digitais.", "Google Trends US", "A partir de", "R$ 57", "★ 4.8 • Monetização USD • Passo a passo", "https://images.unsplash.com/photo-1611162616475-46b635cb6868?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com/trends/explore?geo=US&q=Faceless%20YouTube%20AI", "https://hotmart.com/pt-br/marketplace/produtos?q=canal+dark+ia", "https://hotmart.com/pt-br/marketplace/produtos?q=canal+dark+ia", "https://hotmart.com", now_str),

            # EUROPA
            ("Notion Freelancer & Agency OS", "Painel Operacional Completo para Freelancers e Agências no Notion", "Europa", "Europa (Reino Unido) 🇬🇧", "Templates & Planilhas", "ticket_baixo", "Workspace pronto para gerenciar clientes, propostas, prazos, entregas e faturamento em um único link.", "Altíssima adoção entre trabalhadores remotos na Europa.", "Designers, editores de vídeo e gestores de tráfego.", "Google Trends UK", "A partir de", "R$ 59", "★ 4.9 • Top UK • Duplicação em 1 clique", "https://images.unsplash.com/photo-1507925921958-8a62f3d1a50d?auto=format&fit=crop&w=800&q=80", 0, 94, "https://trends.google.com/trends/explore?geo=GB&q=Notion%20Freelancer%20Template", "https://hotmart.com/pt-br/marketplace/produtos?q=notion+freelancer", "https://www.notion.so/templates/search?query=freelancer", "https://hotmart.com", now_str),
            ("AI SEO & Blog Content Generator", "Ferramenta Web de Criação de Artigos Otimizados para Google", "Europa", "Europa (Alemanha) 🇩🇪", "Ferramentas & Micro-SaaS", "recorrencia", "Plataforma que pesquisa palavras-chave e estrutura artigos completos prontos para ranquear no Google.", "Muito procurada por afiliados buscando tráfego orgânico.", "Blogueiros, afiliados e redatores.", "Google Trends DE", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.8 • Top EU • 100% Web", "https://images.unsplash.com/photo-1432888498266-38ffec3eaf0a?auto=format&fit=crop&w=800&q=80", 0, 93, "https://trends.google.com/trends/explore?geo=DE&q=AI%20SEO%20Writer", "https://www.google.com/search?q=AI+SEO+Content+Generator", "https://www.google.com/search?q=AI+SEO+Content+Generator", "https://kiwify.com.br", now_str),
            ("Habit & Fitness Tracker Notion + Sheets", "Sistema Digital de Treinos, Dieta e Hábitos Diários", "Europa", "Europa (França) 🇫🇷", "Templates & Planilhas", "ticket_baixo", "Painel visual interativo para acompanhar evolução física, calorias, treinos e consistência semanal.", "Produto perene de altíssima aceitação no nicho fitness.", "Praticantes de musculação e corredores.", "Google Trends FR", "A partir de", "R$ 39", "★ 4.9 • Uso diário • Celular e PC", "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com/trends/explore?geo=FR&q=Notion%20Habit%20Tracker", "https://hotmart.com/pt-br/marketplace/produtos?q=template+habitos+treino", "https://www.notion.so/templates/search?query=habit+tracker", "https://kiwify.com.br", now_str),
            ("AI Presentation & Pitch Deck Builder", "Gerador de Slides e Apresentações Profissionais em Segundos", "Europa", "Europa (Alemanha) 🇩🇪", "Ferramentas & Micro-SaaS", "recorrencia", "Transforma tópicos ou documentos de texto em apresentações visuais prontas para exportar em PPTX ou PDF.", "Forte procura entre professores e palestrantes.", "Palestrantes, professores e consultores.", "Google Trends DE", "Modalidade", "PLANO GRÁTIS + PRO", "★ 4.9 • Slides Rápidos • Exporta PPTX", "https://images.unsplash.com/photo-1557804506-669a67965ba0?auto=format&fit=crop&w=800&q=80", 0, 94, "https://trends.google.com/trends/explore?geo=DE&q=AI%20Presentation%20Maker", "https://www.google.com/search?q=AI+Presentation+Generator", "https://www.google.com/search?q=AI+Presentation+Generator", "https://kiwify.com.br", now_str),

            # AMÉRICA DO SUL
            ("Sistema Gestión Clínicas & Turnos AR", "Sistema Inteligente de Agendamento & Gestão de Clínicas", "América do Sul", "Argentina 🇦🇷", "Templates & Planilhas", "acesso_imediato", "Planilha/sistema automatizado de controle de pacientes, prontuário, agendas e faturamento recorrente.", "Forte adoção por clínicas e consultórios.", "Fisioterapeutas, dentistas e psicólogos.", "Google Trends AR", "A partir de", "R$ 67", "★ 4.9 • Top LATAM • Acesso imediato", "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?auto=format&fit=crop&w=800&q=80", 0, 95, "https://trends.google.com/trends/explore?geo=AR&q=gestion%20turnos%20clinicas", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+gestao+clinica", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+gestao+clinica", "https://kiwify.com.br", now_str),
            ("Curso E-commerce & Produtos Digitais LATAM CO", "Método de Vendas de Infoprodutos e Afiliação para América Latina", "América do Sul", "Colômbia 🇨🇴", "Cursos & IA", "acesso_imediato", "Treinamento focado em operação 100% digital, tráfego direto e monetização em dólar e real.", "Forte interesse por renda online sem estoque físico.", "Empreendedores iniciantes e afiliados.", "Google Trends CO", "Modalidade", "ACESSO COMPLETO", "★ 4.8 • Top CO • 100% Digital", "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com/trends/explore?geo=CO&q=curso%20productos%20digitales", "https://hotmart.com/pt-br/marketplace/produtos?q=produtos+digitais", "https://hotmart.com/pt-br/marketplace/produtos?q=produtos+digitais", "https://hotmart.com", now_str),
            ("Plantilla Finanzas & Inversiones CL", "Planilha Automatizada de Fluxo de Caixa, Dívidas e Metas", "América do Sul", "Chile 🇨🇱", "Templates & Planilhas", "ticket_baixo", "Modelo financeiro limpo com gráficos automáticos de receitas, despesas fixas e reserva de emergência.", "Alta procura por organização financeira pessoal.", "Autônomos, assalariados e famílias.", "Google Trends CL", "A partir de", "R$ 39", "★ 4.8 • Top CL • Entrega imediata", "https://images.unsplash.com/photo-1543286386-713bdd548da4?auto=format&fit=crop&w=800&q=80", 0, 92, "https://trends.google.com/trends/explore?geo=CL&q=plantilla%20finanzas", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+fluxo+de+caixa", "https://hotmart.com/pt-br/marketplace/produtos?q=planilha+fluxo+de+caixa", "https://kiwify.com.br", now_str),
            ("Guia Negócios Digitais & IA para Profissionais UY", "Manual Prático de Posicionamento Digital & Vendas com IA", "América do Sul", "Uruguai 🇺🇾", "E-books & Guias Práticos", "ticket_baixo", "Roteiro prático para profissionais liberais transformarem conhecimento técnico em produtos digitais escaláveis.", "Crescente demanda por monetização de conhecimento.", "Consultores e profissionais da saúde.", "Google Trends UY", "A partir de", "R$ 49", "★ 4.9 • Top UY • Passo a passo", "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=800&q=80", 0, 91, "https://trends.google.com/trends/explore?geo=UY&q=negocios%20digitales%20ia", "https://hotmart.com/pt-br/marketplace/produtos?q=negocios+digitais+ia", "https://hotmart.com/pt-br/marketplace/produtos?q=negocios+digitais+ia", "https://kiwify.com.br", now_str)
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

def build_digital_marketplace_url(fmt, term_origin, term_br):
    if fmt == "Templates & Planilhas":
        return f"https://www.notion.so/templates/search?query={requests.utils.quote(term_origin)}"
    if fmt == "Ferramentas & Micro-SaaS":
        return f"https://www.producthunt.com/search?q={requests.utils.quote(term_origin)}"
    return f"https://hotmart.com/pt-br/marketplace/produtos?q={requests.utils.quote(term_br)}"

def fetch_google_trends_rss(geo_code):
    terms = []
    try:
        resp = requests.get(f"https://trends.google.com/trending/rss?geo={geo_code}", headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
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
        resp = requests.get("https://www.producthunt.com/feed", headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        if resp.status_code == 200:
            root = ET.fromstring(resp.content)
            for entry in root.findall(".//{http://www.w3.org/2005/Atom}entry")[:18]:
                title_el = entry.find("{http://www.w3.org/2005/Atom}title")
                if title_el is not None and title_el.text:
                    items.append(title_el.text.strip())
    except Exception:
        pass
    return items

def save_digital_opportunity(c, conn, term_origin, term_br, continent, region_label, source_name, geo_code="US"):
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

    br_prefixes = ["melhor curso de ia ", "ferramenta de ia para ", "planilha automatica de ", "template notion para ", "ebook guia pratico de ", "prompts chatgpt para "]
    for term in fetch_google_trends_rss("BR") + fetch_native_autocomplete("br", "pt-BR", br_prefixes):
        if is_digital_opportunity(term, nicho):
            save_digital_opportunity(c, conn, term, term.title(), "Brasil", "Brasil 🇧🇷", "Radar Digital BR", "BR")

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
        for term in fetch_google_trends_rss(geo) + fetch_native_autocomplete(gl, hl, prefixes):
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
    return redirect(url_for("admin_panel", msg=f"Varredura digital '{nicho.upper()}' iniciada! Atualize a página em alguns segundos."))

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
            "Curadoria digital administrativa.", "Público digital qualificado.", "Curadoria Faro Global",
            price_prefix, price_value, social_proof, image_url, is_featured, 96,
            affiliate_url, affiliate_url, affiliate_url, affiliate_url, datetime.now().strftime("%d/%m/%Y %H:%M")
        ))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return redirect(url_for("admin_panel", msg="Erro: Já existe um produto com esse identificador."))
    conn.close()
    return redirect(url_for("admin_panel", msg="Produto digital publicado com sucesso!"))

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
    return jsonify({"status": "started", "nicho": nicho, "mode": "100_percent_digital"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
