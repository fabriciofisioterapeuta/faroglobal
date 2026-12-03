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

PUBLIC_HTML = """<!DOCTYPE html>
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
                        <span class="absolute top-2.5 right-2.5 bg-slate-900/85 text-white text-[10px] font-bold px-2.5 py-1 rounded-full">{{ item[4] }}</span>
                    </div>
                    <div class="p-5">
                        <span class="text-[11px] font-bold text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded-full">{{ item[5] }}</span>
                        <h3 class="text-lg font-extrabold text-[#0A2540] leading-snug mt-2">{{ item[2] }}</h3>
                        <p class="text-xs text-slate-600 mt-2 leading-relaxed">{{ item[7] }}</p>
                        <div class="mt-3.5 bg-gradient-to-r from-amber-300 via-yellow-300 to-amber-300 border-2 border-amber-400 rounded-xl py-2.5 px-3 shadow-sm">
                            {% if 'R$' in item[12] %}
                            <div class="flex items-baseline justify-center gap-1.5">
                                <span class="text-[10px] font-black uppercase tracking-wider text-slate-900">{{ item[11] }}</span>
                                <span class="text-2xl font-black text-slate-950 tracking-tight">{{ item[12] }}</span>
                            </div>
                            {% else %}
                            <span class="inline-block bg-[#0A2540] text-amber-300 text-xs font-black tracking-wide px-3 py-1 rounded-lg uppercase">⚡ {{ item[12] }}</span>
                            {% endif %}
                            <p class="text-[10px] font-bold text-slate-900 mt-1">{{ item[13] }}</p>
                        </div>
                    </div>
                </div>
                <div class="px-5 pb-5">
                    <a href="{{ item[20] }}" target="_blank" rel="noopener noreferrer" class="block w-full bg-[#0A2540] hover:bg-emerald-600 text-white font-bold py-3 rounded-xl text-sm transition shadow-sm">
                        {{ 'Baixar Template / Planilha →' if item[5] == 'Templates & Planilhas' else ('Testar Ferramenta Online →' if item[5] == 'Ferramentas & Micro-SaaS' else 'Acessar Conteúdo Digital →') }}
                    </a>
                </div>
            </div>
            {% endfor %}
        </div>
    </section>

    <main class="max-w-5xl mx-auto px-4 pb-16">
        <div class="text-center mb-6">
            <h2 class="text-sm font-extrabold uppercase tracking-wider text-slate-500">
                Catálogo Digital Monitorado (<span id="visibleCount">{{ items|length }}</span> Ativos Digitais)
            </h2>
        </div>
        <div id="cardsGrid" class="grid grid-cols-1 md:grid-cols-3 gap-6">
            {% for item in items %}
            <div class="opp-card bg-white border border-slate-200/90 rounded-2xl overflow-hidden shadow-sm hover:shadow-md transition flex flex-col justify-between text-center"
                 data-cont="{{ item[3] }}" data-cat="{{ item[5] }}" data-offer="{{ item[6] }}"
                 data-text="{{ item[2]|lower }} {{ item[1]|lower }} {{ item[7]|lower }} {{ item[4]|lower }} {{ item[5]|lower }}">
                <div>
                    <div class="relative h-36 w-full bg-slate-100 overflow-hidden">
                        <img src="{{ item[14] }}" alt="{{ item[2] }}" onerror="this.src='https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=800&q=80'" class="w-full h-full object-cover">
                        <span class="absolute top-2.5 left-2.5 bg-white/95 text-slate-800 text-[10px] font-bold px-2.5 py-1 rounded-full shadow-sm">{{ item[4] }}</span>
                        <span class="absolute top-2.5 right-2.5 bg-sky-600 text-white text-[10px] font-bold px-2.5 py-1 rounded-full shadow-sm">{{ item[5] }}</span>
                    </div>
                    <div class="p-5">
                        <h3 class="text-base font-extrabold text-[#0A2540] leading-snug">{{ item[2] }}</h3>
                        <p class="text-xs text-slate-600 mt-2 leading-relaxed">{{ item[7] }}</p>
                        <div class="mt-3.5 bg-gradient-to-r from-amber-200 via-yellow-200 to-amber-200 border border-amber-400 rounded-xl py-2 px-3 shadow-sm">
                            {% if 'R$' in item[12] %}
                            <div class="flex items-baseline justify-center gap-1.5">
                                <span class="text-[10px] font-black uppercase tracking-wider text-slate-800">{{ item[11] }}</span>
                                <span class="text-2xl font-black text-slate-950 tracking-tight">{{ item[12] }}</span>
                            </div>
                            {% else %}
                            <span class="inline-block bg-[#0A2540] text-amber-300 text-[11px] font-black tracking-wide px-2.5 py-1 rounded-lg uppercase">⚡ {{ item[12] }}</span>
                            {% endif %}
                            <p class="text-[10px] font-bold text-slate-800 mt-1">{{ item[13] }}</p>
                        </div>
                    </div>
                </div>
                <div class="px-5 pb-5">
                    <a href="{{ item[20] }}" target="_blank" rel="noopener noreferrer" class="block w-full bg-[#0A2540] hover:bg-emerald-600 text-white font-bold py-2.5 rounded-xl text-xs transition shadow-sm">
                        {{ 'Baixar Template / Planilha →' if item[5] == 'Templates & Planilhas' else ('Testar Ferramenta Online →' if item[5] == 'Ferramentas & Micro-SaaS' else 'Acessar Conteúdo Digital →') }}
                    </a>
                </div>
            </div>
            {% endfor %}
        </div>
        <div id="emptyState" class="hidden text-center py-12 bg-white rounded-2xl border border-slate-200 mt-4">
            <p class="text-slate-600 font-bold text-sm">Nenhum produto digital encontrado com essa combinação de filtros.</p>
            <button onclick="resetFilters()" class="mt-3 text-xs font-bold text-emerald-600 hover:underline">Limpar todos os filtros</button>
        </div>
    </main>

    <footer class="border-t border-slate-200 bg-white py-8 px-4 text-center text-xs text-slate-500">
        <p class="font-bold text-[#0A2540]">FARO GLOBAL • Curadoria Exclusiva de Produtos Digitais & IA</p>
        <p class="mt-1">100% Online • Entrega Imediata • Sem Estoque Físico</p>
    </footer>

    <script>
        let currentCont = 'ALL', currentCat = 'ALL', currentOffer = 'ALL';
        function setContinent(val, btn) {
            currentCont = val;
            document.querySelectorAll('.cont-btn').forEach(b => b.className = 'cont-btn bg-white text-slate-600 border border-slate-200 hover:border-slate-400 px-4 py-2 rounded-full transition');
            btn.className = 'cont-btn bg-[#0A2540] text-white px-4 py-2 rounded-full transition';
            filterCards();
        }
        function setCategory(val, btn) {
            currentCat = val;
            document.querySelectorAll('.cat-btn').forEach(b => b.className = 'cat-btn bg-white text-slate-600 border border-slate-200 hover:border-slate-400 px-3.5 py-1.5 rounded-full transition');
            btn.className = 'cat-btn bg-slate-800 text-white px-3.5 py-1.5 rounded-full transition';
            filterCards();
        }
        function setOffer(val, btn) {
            currentOffer = val;
            document.querySelectorAll('.offer-btn').forEach(b => b.className = 'offer-btn bg-white text-slate-600 border border-slate-200 hover:border-amber-400 px-3 py-1 rounded-full transition');
            btn.className = 'offer-btn bg-amber-400 text-slate-950 border border-amber-500 px-3 py-1 rounded-full transition';
            filterCards();
        }
        function filterCards() {
            const query = document.getElementById('searchInput').value.toLowerCase().trim();
            let visible = 0;
            document.querySelectorAll('.opp-card').forEach(card => {
                const match = (currentCont === 'ALL' || card.dataset.cont === currentCont) &&
                              (currentCat === 'ALL' || card.dataset.cat === currentCat) &&
                              (currentOffer === 'ALL' || card.dataset.offer === currentOffer) &&
                              (!query || card.dataset.text.includes(query));
                card.style.display = match ? 'flex' : 'none';
                if (match) visible++;
            });
            document.getElementById('visibleCount').innerText = visible;
            document.getElementById('emptyState').style.display = visible === 0 ? 'block' : 'none';
        }
        function resetFilters() {
            document.getElementById('searchInput').value = '';
            currentCont = 'ALL'; currentCat = 'ALL'; currentOffer = 'ALL';
            filterCards();
        }
    </script>
</body>
</html>""".replace("__LOGO_SVG__", LOGO_SVG)

LOGIN_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login Admin • Faro Global</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-900 text-slate-100 min-h-screen flex items-center justify-center p-4">
    <div class="w-full max-w-sm bg-slate-800 border border-slate-700 rounded-2xl p-7 shadow-xl">
        <div class="text-center mb-6">
            <h1 class="text-2xl font-black tracking-tight text-white">FARO <span class="text-emerald-400">GLOBAL</span></h1>
            <p class="text-xs text-slate-400 mt-1">Acesso Restrito • Painel Digital</p>
        </div>
        {% if error %}<div class="bg-red-500/20 border border-red-500/50 text-red-200 text-xs font-semibold p-3 rounded-xl mb-4 text-center">{{ error }}</div>{% endif %}
        <form method="POST" class="space-y-4">
            <div>
                <label class="block text-xs font-bold text-slate-300 mb-1.5">Senha Administrativa</label>
                <input type="password" name="password" required placeholder="••••••••••••" class="w-full bg-slate-900 border border-slate-600 rounded-xl px-4 py-3 text-sm text-white focus:outline-none focus:border-emerald-400">
            </div>
            <button type="submit" class="w-full bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-black py-3 rounded-xl text-sm transition">Entrar no Painel →</button>
        </form>
        <div class="mt-5 text-center"><a href="/" class="text-xs text-slate-400 hover:text-white transition">← Voltar para a Vitrine Pública</a></div>
    </div>
</body>
</html>"""

ADMIN_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Painel Admin • Faro Global Digital</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-100 text-slate-900 font-sans antialiased">
    <header class="bg-[#0A2540] text-white py-4 px-6 shadow">
        <div class="max-w-6xl mx-auto flex flex-wrap items-center justify-between gap-4">
            <div>
                <h1 class="text-lg font-black tracking-tight">FARO <span class="text-emerald-400">GLOBAL</span> • ADMIN DIGITAL</h1>
                <p class="text-[11px] text-slate-300">Radar Exclusivo de Produtos Digitais, IA, Templates & Micro-SaaS</p>
            </div>
            <div class="flex items-center gap-3 text-xs font-bold">
                <a href="/" target="_blank" class="bg-white/10 hover:bg-white/20 px-3.5 py-2 rounded-lg transition">Ver Vitrine ↗</a>
                <a href="/admin/logout" class="bg-red-500/80 hover:bg-red-600 px-3.5 py-2 rounded-lg transition">Sair</a>
            </div>
        </div>
    </header>
    <main class="max-w-6xl mx-auto px-4 py-8 space-y-8">
        {% if msg %}<div class="bg-emerald-100 border border-emerald-400 text-emerald-900 px-4 py-3 rounded-xl text-xs font-bold">{{ msg }}</div>{% endif %}
        <section class="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
            <h2 class="text-sm font-black uppercase tracking-wider text-[#0A2540] mb-3">📡 Disparar Varredura Digital (Com Links Diretos Verificados)</h2>
            <div class="flex flex-wrap gap-2.5 text-xs font-bold">
                <form method="POST" action="/admin/scan"><input type="hidden" name="nicho" value="geral"><button type="submit" class="bg-[#0A2540] hover:bg-slate-800 text-white px-4 py-2.5 rounded-xl transition">🌍 Varredura Global</button></form>
                <form method="POST" action="/admin/scan"><input type="hidden" name="nicho" value="brasil"><button type="submit" class="bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2.5 rounded-xl transition">🇧🇷 Digitais Brasil</button></form>
                <form method="POST" action="/admin/scan"><input type="hidden" name="nicho" value="ia"><button type="submit" class="bg-sky-600 hover:bg-sky-700 text-white px-4 py-2.5 rounded-xl transition">🤖 Cursos & Prompts IA</button></form>
                <form method="POST" action="/admin/scan"><input type="hidden" name="nicho" value="planilhas"><button type="submit" class="bg-amber-500 hover:bg-amber-600 text-slate-950 px-4 py-2.5 rounded-xl transition">📊 Templates & Planilhas</button></form>
                <form method="POST" action="/admin/scan"><input type="hidden" name="nicho" value="saas"><button type="submit" class="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2.5 rounded-xl transition">⚡ Micro-SaaS</button></form>
            </div>
        </section>
        <section class="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
            <h2 class="text-sm font-black uppercase tracking-wider text-[#0A2540] mb-4">➕ Cadastrar Novo Produto Digital</h2>
            <form method="POST" action="/admin/add" class="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
                <input type="text" name="term_br" required placeholder="Título do Produto Digital" class="border border-slate-300 rounded-xl px-3.5 py-2.5">
                <input type="text" name="term_origin" required placeholder="Identificador Único" class="border border-slate-300 rounded-xl px-3.5 py-2.5">
                <select name="continent" class="border border-slate-300 rounded-xl px-3.5 py-2.5">
                    <option value="Brasil">Brasil</option><option value="Estados Unidos">Estados Unidos</option><option value="Europa">Europa</option><option value="América do Sul">América do Sul</option>
                </select>
                <input type="text" name="region" value="Brasil 🇧🇷" placeholder="Rótulo Região" class="border border-slate-300 rounded-xl px-3.5 py-2.5">
                <select name="format_type" class="border border-slate-300 rounded-xl px-3.5 py-2.5">
                    <option value="Cursos & IA">Cursos & IA</option><option value="Templates & Planilhas">Templates & Planilhas</option><option value="Ferramentas & Micro-SaaS">Ferramentas & Micro-SaaS</option><option value="E-books & Guias Práticos">E-books & Guias Práticos</option>
                </select>
                <select name="offer_tag" class="border border-slate-300 rounded-xl px-3.5 py-2.5">
                    <option value="ticket_baixo">💸 Ticket Baixo</option><option value="acesso_imediato">⚡ Acesso Imediato</option><option value="recorrencia">🔄 SaaS & Assinatura</option>
                </select>
                <input type="text" name="price_prefix" value="A partir de" placeholder="Prefixo" class="border border-slate-300 rounded-xl px-3.5 py-2.5">
                <input type="text" name="price_value" value="R$ 47" placeholder="Valor" class="border border-slate-300 rounded-xl px-3.5 py-2.5">
                <input type="text" name="social_proof" value="★ 4.9 • 100% Digital • Entrega Imediata" placeholder="Prova Social" class="border border-slate-300 rounded-xl px-3.5 py-2.5">
                <input type="url" name="image_url" value="https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=800&q=80" placeholder="URL da Imagem" class="border border-slate-300 rounded-xl px-3.5 py-2.5 md:col-span-2">
                <label class="flex items-center gap-2 font-bold text-slate-700 px-2"><input type="checkbox" name="is_featured" value="1" class="w-4 h-4"> Destacar no Top 3</label>
                <input type="url" name="affiliate_url" required placeholder="Link Exato Hotmart / Kiwify / SaaS (https://...)" class="border border-slate-300 rounded-xl px-3.5 py-2.5 md:col-span-2">
                <input type="text" name="description" required placeholder="Benefício principal" class="border border-slate-300 rounded-xl px-3.5 py-2.5">
                <button type="submit" class="md:col-span-3 bg-emerald-600 hover:bg-emerald-700 text-white font-black py-3 rounded-xl transition">Publicar Produto Digital →</button>
            </form>
        </section>
        <section class="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm overflow-x-auto">
            <h2 class="text-sm font-black uppercase tracking-wider text-[#0A2540] mb-4">💎 Ativos Digitais na Vitrine ({{ items|length }})</h2>
            <table class="w-full text-left border-collapse text-xs">
                <thead>
                    <tr class="border-b border-slate-200 text-slate-500 uppercase">
                        <th class="py-2.5 px-2">Top 3</th>
                        <th class="py-2.5 px-2">Produto Digital & Fonte Exata</th>
                        <th class="py-2.5 px-2">Mercado / Formato</th>
                        <th class="py-2.5 px-2">Preço & Link Oficial / Afiliado</th>
                        <th class="py-2.5 px-2 text-right">Ações</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-slate-100">
                    {% for item in items %}
                    <tr class="hover:bg-slate-50">
                        <td class="py-3 px-2"><form method="POST" action="/admin/toggle_featured/{{ item[0] }}"><button type="submit" class="px-2.5 py-1 rounded-full font-black {{ 'bg-amber-400 text-slate-950' if item[15] == 1 else 'bg-slate-200 text-slate-600' }}">{{ '🔥 SIM' if item[15] == 1 else 'Não' }}</button></form></td>
                        <td class="py-3 px-2">
                            <div class="font-bold text-[#0A2540]">{{ item[2] }}</div>
                            <div class="text-[11px] text-slate-500 mt-0.5 flex flex-wrap items-center gap-2">
                                <span>{{ item[10] }} • {{ item[21] }}</span>
                                <a href="{{ item[17] }}" target="_blank" rel="noopener noreferrer" class="text-sky-600 hover:underline font-bold">Fonte Exata ↗</a>
                                <a href="{{ item[19] }}" target="_blank" rel="noopener noreferrer" class="text-emerald-700 hover:underline font-bold">Página Direta ↗</a>
                            </div>
                        </td>
                        <td class="py-3 px-2"><div class="font-semibold">{{ item[4] }}</div><div class="text-[11px] text-emerald-700">{{ item[5] }}</div></td>
                        <td class="py-3 px-2">
                            <form method="POST" action="/admin/update/{{ item[0] }}" class="flex flex-wrap items-center gap-1.5">
                                <input type="text" name="price_value" value="{{ item[12] }}" class="w-28 border border-slate-300 rounded-lg px-2 py-1 font-bold">
                                <input type="url" name="affiliate_url" value="{{ item[20] }}" class="w-56 border border-slate-300 rounded-lg px-2 py-1 text-slate-700">
                                <button type="submit" class="bg-[#0A2540] text-white px-2.5 py-1 rounded-lg font-bold hover:bg-emerald-600">Salvar</button>
                            </form>
                        </td>
                        <td class="py-3 px-2 text-right"><form method="POST" action="/admin/delete/{{ item[0] }}" onsubmit="return confirm('Remover?');"><button type="submit" class="text-red-600 hover:underline font-bold">Excluir</button></form></td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </section>
    </main>
</body>
</html>"""
