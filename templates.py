PUBLIC_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Faro Global — Curadoria de Produtos Digitais & Ferramentas de IA</title>
    <meta name="description" content="Descubra os produtos digitais, planilhas, cursos e ferramentas de IA mais bem avaliados e validados do Brasil e do mundo.">
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-50 text-slate-900 font-sans antialiased">
    <!-- Navbar -->
    <header class="bg-slate-950 text-white sticky top-0 z-50 border-b border-slate-800">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
            <a href="/" class="flex items-center gap-2.5">
                <span class="w-8 h-8 rounded-lg bg-amber-500 text-slate-950 font-black flex items-center justify-center text-lg">FG</span>
                <span class="font-bold text-xl tracking-tight">Faro<span class="text-amber-400">Global</span></span>
            </a>
            <nav class="hidden md:flex items-center gap-6 text-sm text-slate-300">
                <a href="#destaques" class="hover:text-white transition">Destaques</a>
                <a href="#catalogo" class="hover:text-white transition">Catálogo Completo</a>
                <a href="/admin" class="text-xs bg-slate-800 hover:bg-slate-700 text-slate-300 px-3 py-1.5 rounded-md transition">Painel</a>
            </nav>
        </div>
    </header>

    <!-- Hero -->
    <section class="bg-gradient-to-b from-slate-950 to-slate-900 text-white py-14 px-4">
        <div class="max-w-4xl mx-auto text-center">
            <span class="inline-block px-3 py-1 rounded-full bg-amber-500/10 border border-amber-400/30 text-amber-300 text-xs font-semibold uppercase tracking-wider mb-4">
                Radar de Alta Demanda • Curadoria Verificada
            </span>
            <h1 class="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight mb-4">
                Os Produtos Digitais e Ferramentas Mais Validados em um Só Lugar
            </h1>
            <p class="text-slate-300 text-base sm:text-lg max-w-2xl mx-auto">
                Selecionamos cursos, planilhas, templates e micro-SaaS com forte aprovação de usuários e acesso imediato.
            </p>
        </div>
    </section>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <!-- Destaques -->
        {% if featured_items %}
        <section id="destaques" class="mb-14">
            <div class="flex items-center justify-between mb-6">
                <h2 class="text-2xl font-bold text-slate-900">🔥 Escolhas em Destaque</h2>
                <span class="text-xs font-semibold uppercase tracking-wider text-amber-700 bg-amber-100 px-3 py-1 rounded-full">Top Conversão</span>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                {% for item in featured_items %}
                <article class="bg-white rounded-2xl shadow-sm border border-amber-200 overflow-hidden flex flex-col hover:shadow-md transition">
                    <div class="relative h-48 bg-slate-200">
                        <img src="{{ item[13] }}" alt="{{ item[2] }}" class="w-full h-full object-cover">
                        <span class="absolute top-3 left-3 bg-slate-950/85 text-white text-xs font-semibold px-2.5 py-1 rounded-md">
                            {{ item[5] }}
                        </span>
                        <span class="absolute top-3 right-3 bg-amber-500 text-slate-950 text-xs font-bold px-2.5 py-1 rounded-md">
                            {{ item[4] }}
                        </span>
                    </div>
                    <div class="p-5 flex-1 flex flex-col">
                        <div class="text-xs font-semibold text-emerald-700 mb-1.5">{{ item[12] }}</div>
                        <h3 class="text-lg font-bold text-slate-900 leading-snug mb-2">
                            <a href="/produto/{{ item[0] }}" class="hover:text-amber-600 transition">{{ item[2] }}</a>
                        </h3>
                        <p class="text-sm text-slate-600 line-clamp-3 mb-4 flex-1">{{ item[7] }}</p>
                        <div class="pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
                            <a href="/produto/{{ item[0] }}" class="text-xs font-semibold text-slate-700 hover:text-slate-950 underline">
                                Ver ficha completa
                            </a>
                            <a href="{{ item[16] }}" target="_blank" rel="noopener noreferrer" class="bg-slate-950 hover:bg-amber-500 hover:text-slate-950 text-white text-xs font-bold px-4 py-2.5 rounded-lg transition">
                                Acessar Oficial →
                            </a>
                        </div>
                    </div>
                </article>
                {% endfor %}
            </div>
        </section>
        {% endif %}

        <!-- Filtros e Catálogo -->
        <section id="catalogo">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
                <div>
                    <h2 class="text-2xl font-bold text-slate-900">Catálogo de Soluções Digitais</h2>
                    <p class="text-sm text-slate-500">Filtre por categoria para encontrar exatamente o que precisa.</p>
                </div>
                <div class="flex flex-wrap gap-2" id="filter-buttons">
                    <button onclick="filterCatalog('ALL', this)" class="filter-btn active px-3.5 py-1.5 rounded-lg text-xs font-bold bg-slate-950 text-white transition">Todos</button>
                    <button onclick="filterCatalog('Cursos & IA', this)" class="filter-btn px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-white border border-slate-200 text-slate-700 hover:bg-slate-100 transition">Cursos & IA</button>
                    <button onclick="filterCatalog('Templates & Planilhas', this)" class="filter-btn px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-white border border-slate-200 text-slate-700 hover:bg-slate-100 transition">Templates & Planilhas</button>
                    <button onclick="filterCatalog('Ferramentas & Micro-SaaS', this)" class="filter-btn px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-white border border-slate-200 text-slate-700 hover:bg-slate-100 transition">Ferramentas & SaaS</button>
                    <button onclick="filterCatalog('E-books & Guias Práticos', this)" class="filter-btn px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-white border border-slate-200 text-slate-700 hover:bg-slate-100 transition">E-books & Guias</button>
                </div>
            </div>

            {% if items %}
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6" id="catalog-grid">
                {% for item in items %}
                <article class="catalog-card bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden flex flex-col hover:shadow-md transition" data-category="{{ item[5] }}">
                    <div class="relative h-44 bg-slate-200">
                        <img src="{{ item[13] }}" alt="{{ item[2] }}" class="w-full h-full object-cover">
                        <span class="absolute top-3 left-3 bg-slate-950/80 text-white text-xs font-semibold px-2.5 py-1 rounded-md">
                            {{ item[5] }}
                        </span>
                        <span class="absolute bottom-3 right-3 bg-white/95 text-slate-900 text-xs font-semibold px-2 py-0.5 rounded shadow-sm">
                            {{ item[4] }}
                        </span>
                    </div>
                    <div class="p-5 flex-1 flex flex-col">
                        <div class="text-xs font-semibold text-emerald-700 mb-1">{{ item[12] }}</div>
                        <h3 class="text-base font-bold text-slate-900 leading-snug mb-2">
                            <a href="/produto/{{ item[0] }}" class="hover:text-amber-600 transition">{{ item[2] }}</a>
                        </h3>
                        <p class="text-sm text-slate-600 line-clamp-3 mb-4 flex-1">{{ item[7] }}</p>
                        <div class="pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
                            <a href="/produto/{{ item[0] }}" class="text-xs font-semibold text-slate-600 hover:text-slate-950 underline">
                                Detalhes
                            </a>
                            <a href="{{ item[16] }}" target="_blank" rel="noopener noreferrer" class="bg-amber-500 hover:bg-amber-400 text-slate-950 text-xs font-bold px-4 py-2 rounded-lg transition">
                                Conhecer Oferta →
                            </a>
                        </div>
                    </div>
                </article>
                {% endfor %}
            </div>
            {% else %}
            <div class="bg-white rounded-2xl border border-slate-200 p-10 text-center text-slate-500">
                Novos produtos validados sendo adicionados em breve.
            </div>
            {% endif %}
        </section>
    </main>

    <footer class="bg-slate-950 text-slate-400 py-8 px-4 mt-16 border-t border-slate-800">
        <div class="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs">
            <p>© 2026 Faro Global — Curadoria Independente de Produtos Digitais.</p>
            <p>Aviso: Podemos receber comissões por indicações qualificadas sem custo extra para você.</p>
        </div>
    </footer>

    <script>
        function filterCatalog(category, btn) {
            document.querySelectorAll('.filter-btn').forEach(b => {
                b.classList.remove('bg-slate-950', 'text-white', 'font-bold');
                b.classList.add('bg-white', 'text-slate-700', 'font-semibold', 'border', 'border-slate-200');
            });
            btn.classList.remove('bg-white', 'text-slate-700', 'font-semibold', 'border', 'border-slate-200');
            btn.classList.add('bg-slate-950', 'text-white', 'font-bold');

            document.querySelectorAll('.catalog-card').forEach(card => {
                if (category === 'ALL' || card.dataset.category === category) {
                    card.style.display = 'flex';
                } else {
                    card.style.display = 'none';
                }
            });
        }
    </script>
</body>
</html>
"""

PRODUCT_DETAIL_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ item[2] }} — Análise e Ficha Técnica | Faro Global</title>
    <meta name="description" content="{{ item[7] }}">
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-50 text-slate-900 font-sans antialiased">
    <header class="bg-slate-950 text-white border-b border-slate-800">
        <div class="max-w-5xl mx-auto px-4 h-16 flex items-center justify-between">
            <a href="/" class="flex items-center gap-2">
                <span class="w-8 h-8 rounded-lg bg-amber-500 text-slate-950 font-black flex items-center justify-center text-lg">FG</span>
                <span class="font-bold text-xl">Faro<span class="text-amber-400">Global</span></span>
            </a>
            <a href="/" class="text-xs font-semibold text-slate-300 hover:text-white">← Voltar ao Catálogo</a>
        </div>
    </header>

    <main class="max-w-5xl mx-auto px-4 py-10">
        <div class="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
            <div class="grid grid-cols-1 md:grid-cols-2">
                <div class="bg-slate-200 min-h-[280px]">
                    <img src="{{ item[13] }}" alt="{{ item[2] }}" class="w-full h-full object-cover">
                </div>
                <div class="p-6 sm:p-8 flex flex-col justify-between">
                    <div>
                        <div class="flex flex-wrap items-center gap-2 mb-3">
                            <span class="bg-slate-900 text-white text-xs font-bold px-2.5 py-1 rounded">{{ item[5] }}</span>
                            <span class="bg-amber-100 text-amber-800 text-xs font-semibold px-2.5 py-1 rounded">{{ item[4] }}</span>
                        </div>
                        <h1 class="text-2xl sm:text-3xl font-extrabold text-slate-900 leading-tight mb-3">{{ item[2] }}</h1>
                        <p class="text-xs font-semibold text-emerald-700 mb-4">{{ item[12] }}</p>
                        <p class="text-slate-600 text-sm leading-relaxed mb-6">{{ item[7] }}</p>
                    </div>

                    <div class="bg-slate-50 rounded-xl p-4 border border-slate-200">
                        <div class="flex items-center justify-between text-xs text-slate-600 mb-3">
                            <span><strong>Plataforma:</strong> {{ item[10] }}</span>
                            <span><strong>Condição:</strong> {{ item[11] }}</span>
                        </div>
                        <a href="{{ item[16] }}" target="_blank" rel="noopener noreferrer" class="block w-full text-center bg-emerald-600 hover:bg-emerald-500 text-white font-extrabold py-3.5 px-6 rounded-xl shadow-sm transition text-sm">
                            Acessar Página Oficial com Segurança →
                        </a>
                    </div>
                </div>
            </div>

            <div class="p-6 sm:p-8 border-t border-slate-200 grid grid-cols-1 md:grid-cols-3 gap-8">
                <div class="md:col-span-2">
                    <h2 class="text-lg font-bold text-slate-900 mb-4">O que está incluso e principais benefícios</h2>
                    <ul class="space-y-2.5">
                        {% for feat in features %}
                        <li class="flex items-start gap-2.5 text-sm text-slate-700">
                            <span class="text-emerald-600 font-bold mt-0.5">✓</span>
                            <span>{{ feat }}</span>
                        </li>
                        {% endfor %}
                    </ul>
                </div>
                <div class="bg-amber-50/70 rounded-xl p-5 border border-amber-200/80">
                    <h3 class="text-sm font-bold text-slate-900 uppercase tracking-wider mb-2">Para quem é indicado?</h3>
                    <p class="text-sm text-slate-700 leading-relaxed mb-4">{{ item[9] }}</p>
                    <div class="text-xs text-slate-500 pt-3 border-t border-amber-200/60">
                        Atualizado em {{ item[17] }}
                    </div>
                </div>
            </div>
        </div>
    </main>
</body>
</html>
"""

LOGIN_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Acesso Administrativo — Faro Global</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-950 text-white min-h-screen flex items-center justify-center p-4">
    <div class="w-full max-w-sm bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-xl">
        <div class="text-center mb-6">
            <span class="inline-flex w-12 h-12 rounded-xl bg-amber-500 text-slate-950 font-black items-center justify-center text-2xl mb-3">FG</span>
            <h1 class="text-xl font-bold">Painel Faro Global</h1>
            <p class="text-xs text-slate-400 mt-1">Área restrita de curadoria e afiliação</p>
        </div>
        {% if error %}
        <div class="bg-red-500/10 border border-red-500/30 text-red-300 text-xs p-3 rounded-lg mb-4 text-center">
            {{ error }}
        </div>
        {% endif %}
        <form method="POST" class="space-y-4">
            <div>
                <label class="block text-xs font-semibold text-slate-300 mb-1.5">Senha de Administrador</label>
                <input type="password" name="password" required autofocus class="w-full bg-slate-950 border border-slate-700 rounded-lg px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-amber-500">
            </div>
            <button type="submit" class="w-full bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold py-2.5 rounded-lg text-sm transition">
                Entrar no Painel
            </button>
        </form>
        <div class="mt-6 text-center">
            <a href="/" class="text-xs text-slate-500 hover:text-slate-300">← Voltar para a vitrine</a>
        </div>
    </div>
</body>
</html>
"""

ADMIN_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Admin — Faro Global</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-100 text-slate-900 font-sans pb-16">
    <header class="bg-slate-950 text-white border-b border-slate-800">
        <div class="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
            <div class="flex items-center gap-3">
                <span class="w-8 h-8 rounded-lg bg-amber-500 text-slate-950 font-black flex items-center justify-center">FG</span>
                <span class="font-bold text-lg">Painel de Curadoria</span>
            </div>
            <div class="flex items-center gap-4 text-xs">
                <a href="/" target="_blank" class="text-amber-400 hover:underline font-semibold">Ver Site Público ↗</a>
                <a href="/admin/logout" class="bg-slate-800 hover:bg-slate-700 px-3 py-1.5 rounded text-slate-300">Sair</a>
            </div>
        </div>
    </header>

    <main class="max-w-7xl mx-auto px-4 py-8 space-y-8">
        {% if msg %}
        <div class="bg-emerald-50 border border-emerald-300 text-emerald-900 px-4 py-3 rounded-xl text-sm font-medium shadow-sm">
            {{ msg }}
        </div>
        {% endif %}

        <!-- Status das APIs e Radar -->
        <section class="bg-white rounded-2xl p-6 shadow-sm border border-slate-200">
            <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-5 border-b border-slate-100">
                <div>
                    <h2 class="text-lg font-bold text-slate-900">🤖 Radar Automático de Mais Vendidos</h2>
                    <p class="text-xs text-slate-500 mt-0.5">Busca produtos com avaliações altas (Score ≥ 80) e envia para Rascunhos Pendentes.</p>
                </div>
                <div class="flex items-center gap-2 text-xs">
                    <span class="px-2.5 py-1 rounded-full font-semibold {{ 'bg-emerald-100 text-emerald-800' if has_serper else 'bg-red-100 text-red-800' }}">
                        Serper: {{ 'Ativo ✓' if has_serper else 'Falta Chave ✗' }}
                    </span>
                    <span class="px-2.5 py-1 rounded-full font-semibold {{ 'bg-emerald-100 text-emerald-800' if has_gemini else 'bg-amber-100 text-amber-800' }}">
                        Gemini IA: {{ 'Ativo ✓' if has_gemini else 'Modo Básico' }}
                    </span>
                </div>
            </div>

            <div class="pt-5 flex flex-wrap gap-2.5">
                <form method="POST" action="/admin/scan">
                    <input type="hidden" name="nicho" value="geral">
                    <button type="submit" class="bg-slate-950 hover:bg-slate-800 text-white text-xs font-bold px-4 py-2.5 rounded-lg transition">
                        🌍 Buscar Geral (Hotmart + Kiwify + Eduzz)
                    </button>
                </form>
                <form method="POST" action="/admin/scan">
                    <input type="hidden" name="nicho" value="brasil">
                    <button type="submit" class="bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold px-4 py-2.5 rounded-lg transition">
                        🇧🇷 Hotmart & Kiwify BR
                    </button>
                </form>
                <form method="POST" action="/admin/scan">
                    <input type="hidden" name="nicho" value="ia">
                    <button type="submit" class="bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold px-4 py-2.5 rounded-lg transition">
                        🧠 Cursos & Ferramentas de IA
                    </button>
                </form>
                <form method="POST" action="/admin/scan">
                    <input type="hidden" name="nicho" value="planilhas">
                    <button type="submit" class="bg-amber-500 hover:bg-amber-400 text-slate-950 text-xs font-bold px-4 py-2.5 rounded-lg transition">
                        📊 Planilhas & Templates
                    </button>
                </form>
            </div>
        </section>

        <!-- Rascunhos Pendentes -->
        <section class="bg-amber-50/80 rounded-2xl p-6 shadow-sm border border-amber-300">
            <div class="flex items-center justify-between mb-4">
                <div>
                    <h2 class="text-lg font-bold text-amber-950">⏳ Rascunhos Pendentes de Aprovação ({{ draft_items|length }})</h2>
                    <p class="text-xs text-amber-800">Abra o link original, pegue seu link de afiliado na Hotmart/Kiwify/Eduzz, cole abaixo e publique.</p>
                </div>
            </div>

            {% if draft_items %}
            <div class="space-y-4">
                {% for item in draft_items %}
                <div class="bg-white rounded-xl p-5 border border-amber-200 shadow-sm">
                    <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4 mb-3">
                        <div>
                            <div class="flex items-center gap-2 mb-1">
                                <span class="bg-emerald-100 text-emerald-800 text-xs font-bold px-2 py-0.5 rounded">Score {{ item[18] }}/100</span>
                                <span class="text-xs font-semibold text-slate-500">{{ item[5] }} • {{ item[10] }}</span>
                            </div>
                            <p class="text-xs text-slate-600 mt-1">{{ item[7] }}</p>
                        </div>
                        <a href="{{ item[1] }}" target="_blank" rel="noopener noreferrer" class="shrink-0 bg-slate-100 hover:bg-slate-200 text-slate-800 text-xs font-bold px-3.5 py-2 rounded-lg transition">
                            Abrir Página Original ↗
                        </a>
                    </div>

                    <form method="POST" action="/admin/approve/{{ item[0] }}" class="grid grid-cols-1 md:grid-cols-12 gap-3 pt-3 border-t border-slate-100">
                        <div class="md:col-span-5">
                            <label class="block text-[11px] font-bold text-slate-500 uppercase mb-1">Título na Vitrine</label>
                            <input type="text" name="title" value="{{ item[2] }}" required class="w-full border border-slate-300 rounded-lg px-3 py-2 text-xs">
                        </div>
                        <div class="md:col-span-5">
                            <label class="block text-[11px] font-bold text-emerald-700 uppercase mb-1">Seu Link de Afiliado (HotLink / Kiwify / Eduzz)</label>
                            <input type="url" name="affiliate_url" value="{{ item[16] }}" required class="w-full border border-emerald-400 bg-emerald-50/30 rounded-lg px-3 py-2 text-xs">
                        </div>
                        <div class="md:col-span-2 flex items-end gap-2">
                            <button type="submit" class="w-full bg-emerald-600 hover:bg-emerald-500 text-white font-bold py-2 px-3 rounded-lg text-xs transition">
                                ✓ Publicar
                            </button>
                        </div>
                    </form>
                    <div class="mt-2 flex justify-end">
                        <form method="POST" action="/admin/delete/{{ item[0] }}">
                            <button type="submit" class="text-[11px] text-red-600 hover:underline">Descartar Rascunho</button>
                        </form>
                    </div>
                </div>
                {% endfor %}
            </div>
            {% else %}
            <div class="bg-white/80 rounded-xl p-6 text-center text-xs text-amber-900 border border-amber-200">
                Nenhum rascunho pendente no momento. Clique em um dos botões do Radar acima para buscar produtos!
            </div>
            {% endif %}
        </section>

        <!-- Produtos Publicados -->
        <section class="bg-white rounded-2xl p-6 shadow-sm border border-slate-200">
            <h2 class="text-lg font-bold text-slate-900 mb-4">✅ Produtos Publicados no Site ({{ published_items|length }})</h2>
            <div class="space-y-4">
                {% for item in published_items %}
                <div class="border border-slate-200 rounded-xl p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
                    <div class="flex-1">
                        <div class="flex items-center gap-2 mb-1">
                            {% if item[14] == 1 %}
                            <span class="bg-amber-400 text-slate-950 text-[11px] font-extrabold px-2 py-0.5 rounded">★ DESTAQUE</span>
                            {% endif %}
                            <span class="text-xs font-semibold text-slate-500">{{ item[5] }} • {{ item[4] }}</span>
                            <a href="/produto/{{ item[0] }}" target="_blank" class="text-xs text-blue-600 hover:underline">Ver página ↗</a>
                        </div>
                        <h3 class="font-bold text-sm text-slate-900">{{ item[2] }}</h3>

                        <form method="POST" action="/admin/update/{{ item[0] }}" class="mt-2.5 flex flex-col sm:flex-row gap-2">
                            <input type="text" name="guarantee" value="{{ item[11] }}" placeholder="Garantia / Condição" class="border border-slate-300 rounded px-2.5 py-1.5 text-xs sm:w-48">
                            <input type="url" name="affiliate_url" value="{{ item[16] }}" placeholder="Link de Afiliado" class="border border-slate-300 rounded px-2.5 py-1.5 text-xs flex-1">
                            <button type="submit" class="bg-slate-800 hover:bg-slate-700 text-white text-xs font-semibold px-3 py-1.5 rounded">Salvar</button>
                        </form>
                    </div>

                    <div class="flex items-center gap-2 shrink-0">
                        <form method="POST" action="/admin/toggle_featured/{{ item[0] }}">
                            <button type="submit" class="bg-amber-100 hover:bg-amber-200 text-amber-900 text-xs font-bold px-3 py-2 rounded-lg">
                                {{ 'Tirar Destaque' if item[14] == 1 else '★ Destacar' }}
                            </button>
                        </form>
                        <form method="POST" action="/admin/delete/{{ item[0] }}" onsubmit="return confirm('Remover este produto?');">
                            <button type="submit" class="bg-red-50 hover:bg-red-100 text-red-700 text-xs font-bold px-3 py-2 rounded-lg">
                                Excluir
                            </button>
                        </form>
                    </div>
                </div>
                {% endfor %}
            </div>
        </section>

        <!-- Cadastro Manual -->
        <section class="bg-white rounded-2xl p-6 shadow-sm border border-slate-200">
            <h2 class="text-lg font-bold text-slate-900 mb-4">➕ Cadastrar Produto Manualmente</h2>
            <form method="POST" action="/admin/add" class="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div>
                    <label class="block font-bold text-slate-700 mb-1">Nome do Produto *</label>
                    <input type="text" name="title" required placeholder="Ex: Planilha Controle Financeiro 2026" class="w-full border border-slate-300 rounded-lg px-3 py-2">
                </div>
                <div>
                    <label class="block font-bold text-emerald-700 mb-1">Seu Link de Afiliado *</label>
                    <input type="url" name="affiliate_url" required placeholder="https://go.hotmart.com/..." class="w-full border border-slate-300 rounded-lg px-3 py-2">
                </div>
                <div>
                    <label class="block font-bold text-slate-700 mb-1">Categoria</label>
                    <select name="format_type" class="w-full border border-slate-300 rounded-lg px-3 py-2">
                        <option value="Cursos & IA">Cursos & IA</option>
                        <option value="Templates & Planilhas">Templates & Planilhas</option>
                        <option value="Ferramentas & Micro-SaaS">Ferramentas & Micro-SaaS</option>
                        <option value="E-books & Guias Práticos">E-books & Guias Práticos</option>
                    </select>
                </div>
                <div>
                    <label class="block font-bold text-slate-700 mb-1">Região</label>
                    <select name="region" class="w-full border border-slate-300 rounded-lg px-3 py-2">
                        <option value="Brasil 🇧🇷">Brasil 🇧🇷</option>
                        <option value="Estados Unidos 🇺🇸">Estados Unidos 🇺🇸</option>
                        <option value="Europa 🇪🇺">Europa 🇪🇺</option>
                    </select>
                </div>
                <div class="md:col-span-2">
                    <label class="block font-bold text-slate-700 mb-1">Resumo do Produto *</label>
                    <textarea name="summary" rows="2" required placeholder="Explique em 2 linhas o que o produto resolve..." class="w-full border border-slate-300 rounded-lg px-3 py-2"></textarea>
                </div>
                <div class="md:col-span-2">
                    <label class="block font-bold text-slate-700 mb-1">O que está incluso (1 item por linha)</label>
                    <textarea name="features" rows="3" placeholder="Acesso vitalício&#10;Planilha automatizada&#10;Bônus exclusivos" class="w-full border border-slate-300 rounded-lg px-3 py-2"></textarea>
                </div>
                <div>
                    <label class="block font-bold text-slate-700 mb-1">Garantia / Condição</label>
                    <input type="text" name="guarantee" value="7 dias de garantia" class="w-full border border-slate-300 rounded-lg px-3 py-2">
                </div>
                <div class="flex items-center gap-2 pt-5">
                    <input type="checkbox" name="is_featured" value="1" id="feat_check" class="rounded">
                    <label for="feat_check" class="font-bold text-slate-700">Colocar em Destaque no topo da vitrine</label>
                </div>
                <div class="md:col-span-2">
                    <button type="submit" class="bg-slate-950 hover:bg-slate-800 text-white font-bold px-6 py-2.5 rounded-lg transition">
                        Publicar Produto na Vitrine
                    </button>
                </div>
            </form>
        </section>
    </main>
</body>
</html>
"""
