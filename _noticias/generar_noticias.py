#!/usr/bin/env python3
"""Genera las páginas estáticas de Noticias de SugarPlantCalc (ES/EN/PT)
y el bloque de 3 noticias de la portada, a partir de _noticias/noticias.json.

Uso:  python3 _noticias/generar_noticias.py   (desde la raíz del sitio)
Es idempotente: se puede correr las veces que haga falta.
"""
import datetime as dt
import html
import json
import os
import re

RAIZ = os.environ.get("NOTICIAS_RAIZ") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.environ.get("NOTICIAS_DATOS") or os.path.join(RAIZ, "_noticias", "noticias.json")
SITIO = "https://sugarplantcalc.com"
DIAS_VISIBLES = 30  # ventana móvil: lo publicado hace más de 30 días pasa al Archivo mensual

LANGS = {
    "es": {"ruta": "noticias", "home": "/", "calc": "/calculadoras/"},
    "en": {"ruta": "en/news", "home": "/en/", "calc": "/en/calculadoras/"},
    "pt": {"ruta": "pt/noticias", "home": "/pt/", "calc": "/pt/calculadoras/"},
}

T = {
    "title": {"es": "Noticias técnicas de fábrica | SugarPlantCalc",
              "en": "Sugar factory technical news | SugarPlantCalc",
              "pt": "Notícias técnicas de fábrica | SugarPlantCalc"},
    "desc": {"es": "Lo nuevo en tecnología azucarera dentro del ingenio de caña: molienda, clarificación, evaporación, cristalización, enzimas, control de proceso y energía. Seleccionado y revisado por el editor.",
             "en": "What's new in cane sugar factory technology: milling, clarification, evaporation, crystallization, enzymes, process control and energy. Selected and reviewed by the editor.",
             "pt": "O que há de novo em tecnologia de fábrica de açúcar de cana: moagem, clarificação, evaporação, cristalização, enzimas, controle de processo e energia. Selecionado e revisado pelo editor."},
    "h1": {"es": "Noticias técnicas de fábrica", "en": "Sugar factory technical news", "pt": "Notícias técnicas de fábrica"},
    "sub": {"es": "Artículos y novedades de tecnología azucarera en el ingenio de caña, seleccionados cada semana y revisados por el editor.",
            "en": "Articles and news on cane sugar factory technology, selected every week and reviewed by the editor.",
            "pt": "Artigos e novidades de tecnologia de fábrica de açúcar de cana, selecionados toda semana e revisados pelo editor."},
    "volver": {"es": "SugarPlantCalc.com", "en": "SugarPlantCalc.com", "pt": "SugarPlantCalc.com"},
    "semana": {"es": "Esta semana", "en": "This week", "pt": "Esta semana"},
    "recientes": {"es": "Últimos 30 días", "en": "Last 30 days", "pt": "Últimos 30 dias"},
    "ver_archivo": {"es": "Ver el archivo de meses anteriores", "en": "See the archive of previous months", "pt": "Ver o arquivo dos meses anteriores"},
    "archivo": {"es": "Archivo", "en": "Archive", "pt": "Arquivo"},
    "archivo_vacio": {"es": "Todavía no hay noticias archivadas. Las noticias pasan aquí 30 días después de publicarse.", "en": "No archived news yet. News moves here 30 days after it is published.", "pt": "Ainda não há notícias arquivadas. As notícias vêm para cá 30 dias após a publicação."},
    "volver_noticias": {"es": "Volver a las noticias recientes", "en": "Back to recent news", "pt": "Voltar às notícias recentes"},
    "sub_archivo": {"es": "Todo lo publicado en la sección, ordenado por mes.", "en": "Everything published in this section, by month.", "pt": "Tudo o que foi publicado na seção, por mês."},
    "desc_archivo": {"es": "Archivo mensual de noticias y artículos técnicos de fábrica de azúcar de caña: molienda, clarificación, evaporación, cristalización, energía.", "en": "Monthly archive of cane sugar factory technical news and articles: milling, clarification, evaporation, crystallization, energy.", "pt": "Arquivo mensal de notícias e artigos técnicos de fábrica de açúcar de cana: moagem, clarificação, evaporação, cristalização, energia."},
    "muestra_lbl": {"es": "Muestra de diseño", "en": "Design sample", "pt": "Amostra de design"},
    "todas": {"es": "Todas", "en": "All", "pt": "Todas"},
    "articulo": {"es": "Artículo científico", "en": "Scientific article", "pt": "Artigo científico"},
    "noticia": {"es": "Noticia", "en": "News", "pt": "Notícia"},
    "evento": {"es": "Evento", "en": "Event", "pt": "Evento"},
    "resumen_lbl": {"es": "Resumen asistido por IA, revisado por el editor",
                    "en": "AI-assisted summary, reviewed by the editor",
                    "pt": "Resumo assistido por IA, revisado pelo editor"},
    "resumen_ph": {"es": "Aquí irá el resumen de un párrafo: idea central, dato clave y por qué le importa al ingeniero de ingenio.",
                   "en": "The one-paragraph summary will go here: main idea, key figure and why it matters to a mill engineer.",
                   "pt": "Aqui ficará o resumo de um parágrafo: ideia central, dado-chave e por que importa ao engenheiro de usina."},
    "leer": {"es": "Leer en la fuente", "en": "Read at the source", "pt": "Ler na fonte"},
    "calc": {"es": "Calculadora relacionada", "en": "Related calculator", "pt": "Calculadora relacionada"},
    "vacio": {"es": "Esta semana no hubo novedades que valieran la pena. Vuelve la próxima semana.",
              "en": "Nothing worth publishing this week. Check back next week.",
              "pt": "Nesta semana não houve novidades que valessem a pena. Volte na próxima semana."},
    "nota": {"es": "Las noticias se renuevan cada semana. Titulares y enlaces pertenecen a sus fuentes; los resúmenes son propios. Si un artículo es de pago, el resumen se basa en su resumen público (abstract).",
             "en": "News is refreshed every week. Headlines and links belong to their sources; summaries are our own. For paywalled articles the summary is based on the public abstract.",
             "pt": "As notícias são renovadas toda semana. Títulos e links pertencem às suas fontes; os resumos são próprios. Se um artigo é pago, o resumo se baseia no resumo público (abstract)."},
    "muestra": {"es": "VISTA PREVIA LOCAL — Artículos reales encontrados en la prueba de fuentes; los resúmenes son marcadores de posición. Nada de esto está publicado.",
                "en": "LOCAL PREVIEW — Real articles found while testing sources; summaries are placeholders. Nothing here is published.",
                "pt": "PRÉVIA LOCAL — Artigos reais encontrados no teste de fontes; os resumos são marcadores. Nada disto está publicado."},
    "cookies": {"es": "Preferencias de cookies", "en": "Cookie preferences", "pt": "Preferências de cookies"},
    # portada
    "home_badge": {"es": "Noticias", "en": "News", "pt": "Notícias"},
    "home_h2": {"es": "Lo nuevo en tecnología de fábrica", "en": "What's new in factory technology", "pt": "O que há de novo em tecnologia de fábrica"},
    "home_p": {"es": "Cada semana, hasta 8 artículos y novedades del proceso dentro del ingenio, revisados por el editor.",
               "en": "Every week, up to 8 articles and updates on in-mill processing, reviewed by the editor.",
               "pt": "Toda semana, até 8 artigos e novidades do processo dentro da usina, revisados pelo editor."},
    "home_btn": {"es": "Ver todas las noticias →", "en": "See all news →", "pt": "Ver todas as notícias →"},
    "nav": {"es": "Noticias", "en": "News", "pt": "Notícias"},
    "leer_mas": {"es": "Leer el resumen", "en": "Read the summary", "pt": "Ler o resumo"},
    "car_lbl": {"es": "Noticias recientes", "en": "Recent news", "pt": "Notícias recentes"},
    "car_prev": {"es": "Noticia anterior", "en": "Previous story", "pt": "Notícia anterior"},
    "car_next": {"es": "Noticia siguiente", "en": "Next story", "pt": "Próxima notícia"},
    "car_ir": {"es": "Ir a la noticia", "en": "Go to story", "pt": "Ir para a notícia"},
}

AREAS = {
    "molienda": {"es": "Molienda y extracción", "en": "Milling and extraction", "pt": "Moagem e extração"},
    "clarif": {"es": "Clarificación", "en": "Clarification", "pt": "Clarificação"},
    "evap": {"es": "Evaporación y vapor", "en": "Evaporation and steam", "pt": "Evaporação e vapor"},
    "crist": {"es": "Cristalización y tachos", "en": "Crystallization and pans", "pt": "Cristalização e cozedores"},
    "enz": {"es": "Enzimas y deterioro", "en": "Enzymes and deterioration", "pt": "Enzimas e deterioração"},
    "control": {"es": "Control de proceso y laboratorio", "en": "Process control and laboratory", "pt": "Controle de processo e laboratório"},
    "energia": {"es": "Energía del ingenio", "en": "Mill energy", "pt": "Energia da usina"},
}

# slug ES -> (slug EN, slug PT, nombre ES, EN, PT)
CALCS = {
    "conversor-unidades-azucar": ("sugar-industry-unit-converter", "conversor-de-unidades-industria-acucareira", "Conversión de unidades", "Unit converter", "Conversor de unidades"),
    "calculadora-pureza-brix-pol": ("brix-pol-purity-calculator", "calculadora-pureza-brix-pol", "Pureza (Brix y Pol)", "Purity (Brix and Pol)", "Pureza (Brix e Pol)"),
    "densidad-brix-jugo-meladura-miel": ("juice-syrup-molasses-density-calculator", "calculadora-densidade-caldo-xarope-mel", "Densidad", "Density", "Densidade"),
    "rendimiento-fabril-azucar": ("sugar-factory-yield-calculator", "calculadora-rendimento-fabril-acucar", "Rendimiento fabril", "Factory yield", "Rendimento fabril"),
    "tandem-molinos-extraccion-pol": ("mill-tandem-pol-extraction-calculator", "tandem-moendas-calculadora-extracao-pol", "Tándem de molinos", "Mill tandem", "Tandem de moendas"),
    "dosificacion-dextranasa-cana": ("dextranase-dosing-calculator-sugarcane", "calculadora-dosagem-dextranase-cana", "Dextranasa", "Dextranase", "Dextranase"),
    "dosificacion-alfa-amilasa-jugo": ("alpha-amylase-dosing-calculator-juice", "calculadora-dosagem-alfa-amilase-caldo", "Alfa-amilasa", "Alpha-amylase", "Alfa-amilase"),
    "acido-fosforico-clarificacion": ("phosphoric-acid-clarification-calculator", "calculadora-acido-fosforico-clarificacao", "Ácido fosfórico", "Phosphoric acid", "Ácido fosfórico"),
    "lechada-de-cal-grados-baume": ("milk-of-lime-baume-calculator", "calculadora-leite-de-cal-graus-baume", "Lechada de cal", "Milk of lime", "Leite de cal"),
    "dosis-floculante-clarificador": ("flocculant-dosing-calculator-clarifier", "calculadora-dosagem-floculante-clarificador", "Floculante", "Flocculant", "Floculante"),
    "prueba-de-jarras-jar-test": ("jar-test-calculator-clarification", "calculadora-teste-de-jarros-clarificacao", "Prueba de jarras", "Jar test", "Teste de jarros"),
    "evaporacion-multiple-efecto-economia-vapor": ("multiple-effect-evaporation-steam-economy-calculator", "calculadora-evaporacao-multiplo-efeito-economia-vapor", "Evaporación y economía de vapor", "Evaporation and steam economy", "Evaporação e economia de vapor"),
    "sobresaturacion-solubilidad-sacarosa": ("sucrose-solubility-supersaturation-calculator", "calculadora-solubilidade-supersaturacao-sacarose", "Solubilidad de sacarosa", "Sucrose solubility", "Solubilidade da sacarose"),
    "formula-sjm-cristalizacion-tachos": ("sjm-formula-massecuite-crystallization", "formula-sjm-cristalizacao-cozimento", "Cristalización y tachos (S-J-M)", "Crystallization and pans (SJM)", "Cristalização e cozimento (S-J-M)"),
}

MESES = {
    "es": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "pt": ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"],
}

E = html.escape


def fecha_txt(iso, lang):
    d = dt.date.fromisoformat(iso)
    m = MESES[lang][d.month - 1]
    return f"{m} {d.day}, {d.year}" if lang == "en" else f"{d.day} {m} {d.year}"


def calc_link(slug, lang):
    if not slug or slug not in CALCS:
        return None
    en, pt, nes, nen, npt = CALCS[slug]
    href = {"es": f"/calculadoras/{slug}/", "en": f"/en/calculadoras/{en}/", "pt": f"/pt/calculadoras/{pt}/"}[lang]
    return href, {"es": nes, "en": nen, "pt": npt}[lang]


def pub(i):
    return i.get("publicado") or i["fecha"]


def separar(datos):
    """Devuelve (visibles, archivados). Visible = publicado hace 30 días o menos."""
    items = sorted(datos["items"], key=lambda i: (pub(i), i["fecha"], i["id"]), reverse=True)
    if datos.get("muestra"):
        return items, []
    hoy = dt.date.today()
    vis = [i for i in items if (hoy - dt.date.fromisoformat(pub(i))).days <= DIAS_VISIBLES]
    arch = [i for i in items if i not in vis]
    return vis, arch


def tarjeta(i, lang, muestra, compacta=False):
    area = AREAS.get(i["area"], {}).get(lang, "")
    tipo = T.get(i.get("tipo", "articulo"), T["articulo"])[lang]
    meta = f'{E(i["fuente"])} · {fecha_txt(i["fecha"], lang)} · {E(i.get("idioma", "en").upper())}'
    if i.get("resumen"):
        res = f'<p class="nc-res">{E(i["resumen"])}</p>'
    elif muestra:
        res = f'<p class="nc-res nc-ph">{E(T["resumen_ph"][lang])}</p>'
    else:
        res = ""
    res_blk = (f'<div class="nc-resbox"><span class="nc-reslbl">{E(T["resumen_lbl"][lang])}</span>{res}</div>' if res and not compacta else "")
    if compacta and i.get("resumen"):
        res_blk = f'<p class="nc-ext">{E(i["resumen"])}</p>'
    ancla = f'/{LANGS[lang]["ruta"]}/#n{i["id"]}' 
    cl = calc_link(i.get("calc"), lang)
    calc_html = (f'<a class="nc-calc" href="{cl[0]}">{E(T["calc"][lang])}: {E(cl[1])} ›</a>' if cl and not compacta else "")
    if compacta:
        calc_html = (f'<a class="nc-calc" href="{ancla}">{E(T["leer_mas"][lang])} ›</a>' if i.get("resumen") else "")
    abre = (f'<article class="nc" data-area="{E(i["area"])}">' if compacta
            else f'<article class="nc" id="n{i["id"]}" data-area="{E(i["area"])}">')
    return (
        f'{abre}'
        f'<div class="nc-top"><span class="nc-area">{E(area)}</span><span class="nc-tipo">{E(tipo)}</span></div>'
        f'<h3 class="nc-tt"><a href="{E(i["url"])}" rel="noopener" target="_blank">{E(i["titulo"])}</a></h3>'
        f'<p class="nc-meta">{meta}</p>'
        f'{res_blk}'
        f'<div class="nc-foot"><a class="nc-leer" href="{E(i["url"])}" rel="noopener" target="_blank">{E(T["leer"][lang])} ↗</a>{calc_html}</div>'
        f'</article>'
    )


CSS_NOTICIAS = """
.news-wrap{max-width:560px;margin:0 auto;padding:0 16px calc(40px + env(safe-area-inset-bottom))}
@media(min-width:640px){.news-wrap{max-width:760px}}
@media(min-width:1024px){.news-wrap{max-width:1080px}}
.nh{padding:calc(28px + env(safe-area-inset-top)) 0 8px}
.nh .backsite{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;color:var(--text-muted);text-decoration:none;margin-bottom:14px}
.nh h1{font-family:var(--font-display);font-size:26px;font-weight:600;margin:0}
.nh p{font-size:14.5px;color:var(--text-muted);margin:8px 0 0;max-width:640px}
.nweek{display:flex;align-items:baseline;gap:10px;margin:26px 0 12px}
.nweek h2{font-size:12.5px;font-weight:600;letter-spacing:.5px;text-transform:uppercase;color:var(--accent-gold);margin:0}
.nweek span{font-size:12.5px;color:var(--text-muted)}
.nprev{border-radius:12px;padding:11px 14px;font-size:12.5px;background:rgba(245,179,1,.10);border:1px solid var(--border-gold);color:var(--text-main);margin:18px 0 0}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 16px}
.chip{font:inherit;font-size:12.5px;padding:7px 12px;border-radius:50px;border:1px solid var(--border-color);background:transparent;color:var(--text-muted);cursor:pointer;min-height:36px}
@media(max-width:640px){.chips{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;margin-right:-16px;padding-right:16px}.chips::-webkit-scrollbar{display:none}.chip{flex:0 0 auto}}
.nc{scroll-margin-top:16px}
.nc:target{border-color:var(--accent-gold)}
.chip[aria-pressed="true"]{border-color:var(--accent-gold);color:var(--accent-gold);background:rgba(245,179,1,.08)}
.ngrid{display:grid;grid-template-columns:1fr;gap:12px}
@media(min-width:900px){.ngrid{grid-template-columns:1fr 1fr;gap:14px}}
.nc{display:flex;flex-direction:column;gap:8px;padding:16px;border-radius:var(--radius-md);border:1px solid var(--border-color);background:var(--bg-card)}
@media(hover:hover){.nc:hover{border-color:var(--border-gold)}}
.nc-top{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.nc-area{font-size:11px;font-weight:600;letter-spacing:.3px;text-transform:uppercase;color:#14110A;background:var(--accent-gold);padding:3px 9px;border-radius:50px}
.nc-tipo{font-size:11.5px;color:var(--text-muted)}
.nc-tt{font-family:var(--font-display);font-size:16.5px;font-weight:600;line-height:1.35;margin:2px 0 0}
.nc-tt a{color:var(--text-main);text-decoration:none}
.nc-tt a:hover{color:var(--accent-gold)}
.nc-meta{font-size:12.5px;color:var(--text-muted);margin:0}
.nc-resbox{background:var(--bg-alt);border:1px solid var(--border-color);border-radius:12px;padding:10px 12px}
.nc-reslbl{display:block;font-size:10.5px;font-weight:600;letter-spacing:.3px;text-transform:uppercase;color:var(--text-muted);margin-bottom:4px}
.nc-res{font-size:13.5px;line-height:1.6;margin:0;color:var(--text-main)}
.nc-ph{color:var(--text-muted);font-style:italic}
.nc-foot{display:flex;flex-wrap:wrap;gap:8px 16px;margin-top:auto;padding-top:4px}
.nc-leer,.nc-calc{font-size:13px;color:var(--accent-gold);text-decoration:none;min-height:24px}
.nc-calc{color:var(--text-main)}
.nc-leer:hover,.nc-calc:hover{text-decoration:underline}
.narch{margin:22px 0 0;font-size:14px}
.narch a{color:var(--accent-gold);text-decoration:none}
.narch a:hover{text-decoration:underline}
.alist{list-style:none;padding:0;margin:8px 0 0;display:grid;gap:10px}
.alist li{padding:14px 16px;border:1px solid var(--border-color);border-radius:var(--radius-md);background:var(--bg-card);font-size:15px}
.alist a{color:var(--text-main);text-decoration:none;font-weight:500}
.alist a:hover{color:var(--accent-gold)}
.alist span{color:var(--text-muted);font-size:13px}
.nempty{color:var(--text-muted);font-size:14px;padding:20px 0}
.nnote{font-size:12px;color:var(--text-muted);margin-top:24px;max-width:760px}
@media(max-width:640px){.cookie-banner-text{flex:0 0 auto}}
"""

CSS_HOME = """
.news-home{padding:5rem 0}
.news-home .nh-car{position:relative;margin-top:.5rem}
.news-home .nh-track{display:flex;gap:1rem;overflow-x:auto;scroll-snap-type:x mandatory;scroll-behavior:smooth;scrollbar-width:none;-webkit-overflow-scrolling:touch;padding:.25rem .1rem .5rem;overscroll-behavior-x:contain}
.news-home .nh-track::-webkit-scrollbar{display:none}
.news-home .nh-track:focus-visible{outline:2px solid var(--accent-gold);outline-offset:4px;border-radius:16px}
.news-home .nh-track>.nc{flex:0 0 86%;scroll-snap-align:start}
@media(min-width:640px){.news-home .nh-track>.nc{flex-basis:calc((100% - 2rem)/2.2)}}
@media(min-width:1024px){.news-home .nh-track>.nc{flex-basis:calc((100% - 2rem)/3)}}
.news-home .nc-ext{font-size:.86rem;line-height:1.55;color:var(--text-muted);margin:.15rem 0 0;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.news-home .nc-foot{display:flex;flex-wrap:wrap;gap:.4rem 1rem}
.news-home .nc-calc{font-size:.85rem;color:var(--text-main);text-decoration:none}
.news-home .nc-calc:hover,.news-home .nc-leer:hover{text-decoration:underline}
.news-home .nh-ctl{display:flex;align-items:center;justify-content:center;gap:.9rem;margin-top:1rem}
.news-home .nh-btn{width:40px;height:40px;border-radius:50%;border:1px solid var(--border-color);background:var(--bg-card);color:var(--text-main);font-size:1.2rem;line-height:1;cursor:pointer;display:none}
@media(hover:hover) and (min-width:640px){.news-home .nh-btn{display:inline-flex;align-items:center;justify-content:center}}
.news-home .nh-btn:hover{border-color:var(--accent-gold);color:var(--accent-gold)}
.news-home .nh-dots{display:flex;gap:2px}
.news-home .nh-dot{width:24px;height:24px;padding:0;border:0;background:transparent;cursor:pointer;display:inline-flex;align-items:center;justify-content:center}
.news-home .nh-dot::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--border-color);transition:all .25s}
.news-home .nh-dot[aria-current="true"]::before{width:20px;border-radius:4px;background:var(--accent-gold)}
.news-home .nh-car.sin-mov .nh-ctl{display:none}
.news-home .nc{display:flex;flex-direction:column;gap:.55rem;padding:1.3rem;border-radius:16px;border:1px solid var(--border-color);background:var(--bg-card);text-align:left}
.news-home .nc:hover{border-color:rgba(245,179,1,.28)}
.news-home .nc-top{display:flex;gap:.5rem;flex-wrap:wrap;align-items:center}
.news-home .nc-area{font-size:.7rem;font-weight:600;letter-spacing:.3px;text-transform:uppercase;color:#14110A;background:var(--accent-gold);padding:.2rem .6rem;border-radius:50px}
.news-home .nc-tipo{font-size:.75rem;color:var(--text-muted)}
.news-home .nc-tt{font-size:1.02rem;line-height:1.4;margin:.1rem 0 0}
.news-home .nc-tt a{color:var(--text-main);text-decoration:none}
.news-home .nc-tt a:hover{color:var(--accent-gold)}
.news-home .nc-meta{font-size:.8rem;color:var(--text-muted);margin:0}
.news-home .nc-foot{margin-top:auto}
.news-home .nc-leer{font-size:.85rem;color:var(--accent-gold);text-decoration:none}
.news-home .nh-more{text-align:center;margin-top:2rem}
"""


def leer_plantilla():
    with open(os.path.join(RAIZ, "calculadoras", "index.html"), encoding="utf-8") as f:
        s = f.read()
    root = re.search(r":root \{.*?\n\}", s, re.S).group(0)
    base = re.search(r"\*\{box-sizing.*?\n", s).group(0) + re.search(r"html,body\{.*?\n", s).group(0) + re.search(r"body\{font-family.*?\n", s).group(0)
    cookie_css = "\n".join(l for l in s.splitlines() if l.startswith(".cookie") or l.startswith("@media(max-width:640px){.cookie") or l.startswith("[hidden]"))
    gtag = re.search(r"<!-- Google tag.*?</script>", s, re.S).group(0)
    banner = re.search(r'<div class="cookie-banner".*?\n</div>\n</div>\n</div>', s, re.S).group(0)
    cookie_js = re.search(r"<script>\n\(function \(\) \{\n  var GA_ID.*?</script>", s, re.S).group(0)
    return root, base, cookie_css, gtag, banner, cookie_js


BANNER_TXT = {
    "en": ("We use our own cookies and Google Analytics cookies to understand how this site is used and improve it. Google Analytics only starts if you accept.", "More information", "Reject", "Accept"),
    "pt": ("Usamos cookies próprios e do Google Analytics para entender como este site é usado e melhorá-lo. O Google Analytics só é ativado se você aceitar.", "Mais informações", "Recusar", "Aceitar"),
}


def banner_lang(banner, lang):
    if lang == "es":
        return banner
    txt, mas, rej, acc = BANNER_TXT[lang]
    b = re.sub(r'(<p class="cookie-banner-text">).*?(<a )', lambda m: m.group(1) + txt + " " + m.group(2), banner, flags=re.S)
    b = b.replace(">Más información<", f">{mas}<").replace(">Rechazar<", f">{rej}<").replace(">Aceptar<", f">{acc}<")
    return b.replace('aria-label="Aviso de cookies"', 'aria-label="Cookies"')


def cuerpo_lista(lang, items, muestra):
    areas_presentes = [a for a in AREAS if any(i["area"] == a for i in items)]
    chips = (f'<button class="chip" type="button" data-f="*" aria-pressed="true">{E(T["todas"][lang])}</button>'
             + "".join(f'<button class="chip" type="button" data-f="{a}" aria-pressed="false">{E(AREAS[a][lang])}</button>' for a in areas_presentes))
    return f'<div class="chips" role="group">{chips}</div><div class="ngrid" id="ngrid">' + "".join(tarjeta(i, lang, muestra) for i in items) + "</div>"


def mes_txt(ym, lang):
    y, m = ym.split("-")
    nombres = {"es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
               "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
               "pt": ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]}
    return f"{nombres[lang][int(m) - 1]} {y}"


def html_pagina(lang, plantilla, muestra, rel, title, desc, h1, sub, etiqueta, rango, cuerpo, items_ld, enlace_extra):
    root, base, cookie_css, gtag, banner, cookie_js = plantilla
    canon = f"{SITIO}/{LANGS[lang]['ruta']}/{rel}"
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITIO}/{LANGS[l]["ruta"]}/{rel}">\n' for l in LANGS)
    alt += f'<link rel="alternate" hreflang="x-default" href="{SITIO}/noticias/{rel}">\n'
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": h1, "url": canon, "inLanguage": lang,
          "mainEntity": {"@type": "ItemList", "itemListElement": [
              {"@type": "ListItem", "position": n + 1, "url": i["url"], "name": i["titulo"]} for n, i in enumerate(items_ld)]}}
    prev = f'<p class="nprev">{E(T["muestra"][lang])}</p>' if muestra else ""
    robots = '<meta name="robots" content="noindex">\n' if muestra else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
{gtag}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#121417">
{robots}<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
{alt}<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/img/logo.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/logo.png">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITIO}/assets/img/og-{lang}.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{root}
{base}{CSS_NOTICIAS}
{cookie_css}
@media(max-width:640px){{.cookie-banner-text{{flex:0 0 auto}}}}
</style>
</head>
<body>
{banner_lang(banner, lang)}

<main class="news-wrap">
<header class="nh">
<a class="backsite" href="{LANGS[lang]["home"]}">‹ {E(T["volver"][lang])}</a>
<h1>{E(h1)}</h1>
<p>{E(sub)}</p>
{prev}
</header>
<div class="nweek"><h2>{E(etiqueta)}</h2><span>{rango}</span></div>
{cuerpo}
{enlace_extra}
<p class="nnote">{E(T["nota"][lang])}</p>
<p class="nnote"><a class="js-cookie-prefs" href="#" style="color:var(--accent-gold)">{E(T["cookies"][lang])}</a></p>
</main>
<script>
(function(){{var cs=document.querySelectorAll('.chip'),cards=document.querySelectorAll('#ngrid .nc');
cs.forEach(function(c){{c.addEventListener('click',function(){{var f=c.getAttribute('data-f');
cs.forEach(function(x){{x.setAttribute('aria-pressed',x===c?'true':'false')}});
cards.forEach(function(k){{k.hidden=!(f==='*'||k.getAttribute('data-area')===f)}});}});}});}})();
</script>
{cookie_js}
</body>
</html>
"""


def rango_de(items, lang):
    if not items:
        return ""
    f = sorted(pub(i) for i in items)
    return f'{fecha_txt(f[0], lang)} – {fecha_txt(f[-1], lang)}'


def ventana_txt(lang):
    hoy = dt.date.today()
    return f'{fecha_txt((hoy - dt.timedelta(days=DIAS_VISIBLES)).isoformat(), lang)} – {fecha_txt(hoy.isoformat(), lang)}'


def pagina(lang, items, datos, plantilla, meses_archivo):
    muestra = bool(datos.get("muestra"))
    cuerpo = cuerpo_lista(lang, items, muestra) if items else f'<p class="nempty">{E(T["vacio"][lang])}</p>'
    extra = f'<p class="narch"><a href="/{LANGS[lang]["ruta"]}/archivo/">{E(T["ver_archivo"][lang])} →</a></p>' if meses_archivo or muestra else ""
    return html_pagina(lang, plantilla, muestra, "", T["title"][lang], T["desc"][lang], T["h1"][lang], T["sub"][lang],
                       T["muestra_lbl"][lang] if muestra else T["recientes"][lang], rango_de(items, lang) if muestra else ventana_txt(lang), cuerpo, items, extra)


def pagina_archivo_indice(lang, datos, plantilla, meses):
    muestra = bool(datos.get("muestra"))
    if meses:
        lis = "".join(f'<li><a href="/{LANGS[lang]["ruta"]}/archivo/{ym}/">{E(mes_txt(ym, lang).capitalize())}</a> <span>({n})</span></li>' for ym, n in meses)
        cuerpo = f'<ul class="alist">{lis}</ul>'
    else:
        cuerpo = f'<p class="nempty">{E(T["archivo_vacio"][lang])}</p>'
    extra = f'<p class="narch"><a href="/{LANGS[lang]["ruta"]}/">← {E(T["volver_noticias"][lang])}</a></p>'
    return html_pagina(lang, plantilla, muestra, "archivo/", f'{T["archivo"][lang]} | {T["h1"][lang]} | SugarPlantCalc',
                       T["desc_archivo"][lang], f'{T["archivo"][lang]} — {T["h1"][lang]}', T["sub_archivo"][lang],
                       T["archivo"][lang], "", cuerpo, [], extra)


def pagina_archivo_mes(lang, datos, plantilla, ym, items):
    muestra = bool(datos.get("muestra"))
    mt = mes_txt(ym, lang)
    extra = f'<p class="narch"><a href="/{LANGS[lang]["ruta"]}/archivo/">← {E(T["archivo"][lang])}</a></p>'
    return html_pagina(lang, plantilla, muestra, f"archivo/{ym}/", f'{T["h1"][lang]} — {mt} | SugarPlantCalc',
                       f'{T["desc"][lang]} ({mt})', f'{T["h1"][lang]} — {mt}', T["sub_archivo"][lang],
                       mt.capitalize(), rango_de(items, lang), cuerpo_lista(lang, items, muestra), items, extra)


JS_CARRUSEL = """(function(){var c=document.querySelector('.news-home [data-car]');if(!c)return;
var t=c.querySelector('.nh-track'),cards=t.children,dots=c.querySelector('.nh-dots'),n=cards.length;if(!n)return;
var quieto=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches,pausa=false,visible=true,timer=null,espera=null,PASO=5500;
function paso(){return cards.length>1?cards[1].offsetLeft-cards[0].offsetLeft:t.clientWidth}
function porVista(){return Math.max(1,Math.round(t.clientWidth/paso()))}
function paginas(){return Math.max(1,n-porVista()+1)}
function actual(){return Math.min(paginas()-1,Math.round(t.scrollLeft/paso()))}
function ir(k){var p=paginas();k=((k%p)+p)%p;t.scrollTo({left:k*paso(),behavior:quieto?'auto':'smooth'})}
function pintar(){var p=paginas();c.classList.toggle('sin-mov',p<2);if(dots.children.length!==p){dots.innerHTML='';for(var k=0;k<p;k++){var b=document.createElement('button');b.type='button';b.className='nh-dot';b.setAttribute('aria-label',dots.getAttribute('data-ir')+' '+(k+1));(function(k){b.onclick=function(){ir(k);detener(9000)}})(k);dots.appendChild(b)}}
var a=actual();for(var k=0;k<dots.children.length;k++)dots.children[k].setAttribute('aria-current',k===a?'true':'false')}
function tic(){if(!pausa&&visible&&!document.hidden&&paginas()>1){var a=actual();ir(a>=paginas()-1?0:a+1)}}
function arrancar(){if(quieto||timer)return;timer=setInterval(tic,PASO)}
function detener(ms){pausa=true;clearTimeout(espera);if(ms)espera=setTimeout(function(){pausa=false},ms)}
c.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse')detener()});
c.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse'){pausa=false}});
t.addEventListener('touchstart',function(){detener(9000)},{passive:true});
c.addEventListener('focusin',function(){detener()});c.addEventListener('focusout',function(){detener(4000)});
c.querySelectorAll('.nh-btn').forEach(function(b){b.onclick=function(){ir(actual()+(+b.getAttribute('data-dir')));detener(9000)}});
var r;t.addEventListener('scroll',function(){cancelAnimationFrame(r);r=requestAnimationFrame(pintar)},{passive:true});
window.addEventListener('resize',pintar);
if('IntersectionObserver'in window)new IntersectionObserver(function(es){visible=es[0].isIntersecting}).observe(c);
pintar();arrancar();})();"""


INI = "<!-- NOTICIAS:INICIO -->"
FIN = "<!-- NOTICIAS:FIN -->"


def bloque_portada(lang, items, datos):
    muestra = bool(datos.get("muestra"))
    top = items[:8]
    tarjetas = "".join(tarjeta(i, lang, muestra, compacta=True) for i in top)
    href = "/" + LANGS[lang]["ruta"] + "/"
    return (f'{INI}\n<style>{CSS_HOME}</style>\n'
            f'<section class="news-home" id="noticias">\n<div class="container">\n'
            f'<div class="section-header reveal"><span class="badge">{E(T["home_badge"][lang])}</span>'
            f'<h2>{E(T["home_h2"][lang])}</h2><p>{E(T["home_p"][lang])}</p></div>\n'
            f'<div class="nh-car" data-car>'
            f'<div class="nh-track" tabindex="0" role="region" aria-roledescription="carrusel" aria-label="{E(T["car_lbl"][lang])}">{tarjetas}</div>'
            f'<div class="nh-ctl"><button type="button" class="nh-btn" data-dir="-1" aria-label="{E(T["car_prev"][lang])}">‹</button>'
            f'<div class="nh-dots" data-ir="{E(T["car_ir"][lang])}"></div>'
            f'<button type="button" class="nh-btn" data-dir="1" aria-label="{E(T["car_next"][lang])}">›</button></div></div>\n'
            f'<script>{JS_CARRUSEL}</script>\n'
            f'<div class="nh-more"><a class="btn btn-secondary" href="{href}">{E(T["home_btn"][lang])}</a></div>\n'
            f'</div>\n</section>\n{FIN}\n')


def actualizar_portada(lang, items, datos):
    ruta = {"es": "index.html", "en": "en/index.html", "pt": "pt/index.html"}[lang]
    p = os.path.join(RAIZ, ruta)
    with open(p, encoding="utf-8") as f:
        s = f.read()
    s = re.sub(re.escape(INI) + r".*?" + re.escape(FIN) + r"\n", "", s, flags=re.S)
    ancla = '<section class="compare" id="comparativa">'
    i = s.index(ancla)
    # retrocede hasta el comentario de la sección, si lo hay
    j = s.rfind("<!--", 0, i)
    if j != -1 and s[j:i].count("\n") <= 1:
        i = j
    s = s[:i] + bloque_portada(lang, items, datos) + s[i:]
    # enlace en el menú (una sola vez)
    nav = f'<li class="nav-news"><a href="/{LANGS[lang]["ruta"]}/">{E(T["nav"][lang])}</a></li>'
    if 'class="nav-news"' not in s:
        s = re.sub(r'(<li><a data-i18n="nav_compare"[^\n]*</li>\n)', lambda m: m.group(1) + nav + "\n", s, count=1)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def escribir(rel, contenido):
    p = os.path.join(RAIZ, rel, "index.html")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(contenido)


def main():
    with open(DATOS, encoding="utf-8") as f:
        datos = json.load(f)
    vis, arch = separar(datos)
    por_mes = {}
    for i in arch:
        por_mes.setdefault(pub(i)[:7], []).append(i)
    meses = sorted(((ym, len(v)) for ym, v in por_mes.items()), reverse=True)
    plantilla = leer_plantilla()
    for lang in LANGS:
        r = LANGS[lang]["ruta"]
        escribir(r, pagina(lang, vis, datos, plantilla, meses))
        escribir(f"{r}/archivo", pagina_archivo_indice(lang, datos, plantilla, meses))
        for ym, items in por_mes.items():
            escribir(f"{r}/archivo/{ym}", pagina_archivo_mes(lang, datos, plantilla, ym, items))
        actualizar_portada(lang, vis, datos)
    print(f"OK: {len(vis)} visibles, {len(arch)} en archivo ({len(meses)} meses); páginas ES/EN/PT y portadas actualizadas")
    return vis, meses


if __name__ == "__main__":
    main()
