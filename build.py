#!/usr/bin/env python3
"""Generador de josecanotrainer.com.

Lee las páginas de src/pages/*.html (cabecera entre --- y contenido HTML),
los datos de src/site.json y los archivos de src/static/, y escribe la web
lista para publicar en public/.

Uso:
    python3 build.py            -> web de producción en public/
    python3 build.py --preview  -> copia con enlaces relativos en preview/
                                   (para verla sin servidor o como artefacto)

Sin dependencias: solo la biblioteca estándar de Python 3.
"""
import datetime as dt
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
PREVIEW = "--preview" in sys.argv
OUT = ROOT / ("preview" if PREVIEW else "public")
SITE = json.loads((SRC / "site.json").read_text(encoding="utf-8"))
BASE = SITE["url"].rstrip("/")
TODAY = dt.date.today().isoformat()

NAV = [
    ("/jose-cano/", "Jose Cano"),
    ("/#estudio", "FITROOM"),
    ("/entrenamiento-personal/", "Servicios"),
    ("/blog/", "Blog"),
    ("/contacto/", "Contacto"),
]
FOOTER_NAV = [
    ("/jose-cano/", "Jose Cano"),
    ("/palmares/", "Palmarés"),
    ("/entrenamiento-personal/", "Entrenamiento personal"),
    ("/entrenador-personal-a-domicilio/", "A domicilio"),
    ("/entrenamiento-personal-online/", "Online"),
    ("/nutricion/", "Nutrición"),
    ("/bioimpedancia/", "Bioimpedancia"),
    ("/presoterapia/", "Presoterapia"),
    ("/entrenador-personal-barrio-de-salamanca/", "Barrio de Salamanca"),
    ("/prensa/", "Prensa"),
    ("/libro-esos-malditos-5-kilos/", "Libro"),
    ("/blog/", "Blog"),
    ("/contacto/", "Contacto"),
]
ARTICLES = json.loads((SRC / "blog" / "articulos.json").read_text(encoding="utf-8"))
MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
          "septiembre", "octubre", "noviembre", "diciembre"]
LEGAL = [
    ("/aviso-legal/", "Aviso legal"),
    ("/privacidad/", "Privacidad"),
    ("/cookies/", "Cookies"),
]

# ---------------------------------------------------------------- inglés
NAV_EN = [
    ("/en/jose-cano/", "Jose Cano"),
    ("/en/#estudio", "FITROOM"),
    ("/en/personal-training/", "Services"),
    ("/en/press/", "Press"),
    ("/blog/", "Blog (ES)"),
    ("/en/contact/", "Contact"),
]
FOOTER_NAV_EN = [
    ("/en/jose-cano/", "Jose Cano"),
    ("/en/achievements/", "Achievements"),
    ("/en/personal-training/", "Personal training"),
    ("/en/personal-trainer-at-home/", "At home"),
    ("/en/online-personal-training/", "Online"),
    ("/en/nutrition/", "Nutrition"),
    ("/en/body-composition-analysis/", "Body composition"),
    ("/en/pressotherapy/", "Pressotherapy"),
    ("/en/personal-trainer-salamanca-madrid/", "Barrio de Salamanca"),
    ("/en/press/", "Press"),
    ("/en/book/", "Book"),
    ("/blog/", "Blog (in Spanish)"),
    ("/en/contact/", "Contact"),
]
LEGAL_EN = [
    ("/aviso-legal/", "Legal notice (ES)"),
    ("/privacidad/", "Privacy (ES)"),
    ("/cookies/", "Cookies (ES)"),
]
T = {
    "es": dict(home="Inicio", nav_label="Principal", menu="Abrir menú", cta="Hablemos ↗", skip="Saltar al contenido",
               brand_label="FITROOM by Jose Cano, Barrio de Salamanca. Inicio", footer_tag="Estudio privado de entrenamiento personal, nutrición, bioimpedancia y presoterapia.",
               visit="Visítanos", directions="Cómo llegar ↗", web="La web", follow="Síguenos", related="También te puede interesar", more="Ver más ↗",
               close="Cerrar", locale="es_ES", rev_eyebrow="Reseñas en Google", rev_of="de 5.", rev_all="Ver todas en Google ↗", rev_write="Deja tu reseña ↗",
               rev_label="Reseñas de clientes en Google. Pasa el ratón para pararlas y arrastra para moverlas.", rev_prev="Reseñas anteriores", rev_next="Reseñas siguientes",
               rev_tag="Reseña en Google", stars="5 estrellas", lang_label="Idioma"),
    "en": dict(home="Home", nav_label="Main", menu="Open menu", cta="Let's talk ↗", skip="Skip to content",
               brand_label="FITROOM by Jose Cano, Barrio de Salamanca. Home", footer_tag="Private studio for personal training, nutrition, body composition analysis and pressotherapy.",
               visit="Visit us", directions="Get directions ↗", web="The site", follow="Follow us", related="You may also like", more="Read more ↗",
               close="Close", locale="en_GB", rev_eyebrow="Google reviews", rev_of="out of 5.", rev_all="See all on Google ↗", rev_write="Leave a review ↗",
               rev_label="Client reviews on Google (in Spanish). Hover to pause and drag to move them.", rev_prev="Previous reviews", rev_next="Next reviews",
               rev_tag="Google review · in Spanish", stars="5 stars", lang_label="Language"),
}
ALT_LANG = {}   # ruta -> ruta equivalente en el otro idioma

# ---------------------------------------------------------------- servicios
# Barra horizontal de servicios: arriba de cada página de servicio, fija al bajar.
# Las que tienen página propia se despliegan debajo sin recargar (site.js);
# Express, Fit y Electrofitness no tienen página y se muestran en una ficha corta.
SVC = {
    "es": dict(label="Servicios", home="/entrenamiento-personal/", cta="Consultar con Jose ↗", kicker="Modalidad",
               note="Consulta con Jose el formato y la disponibilidad.", items=[
        ("personal", "/entrenamiento-personal/", "Entrenamiento personal"),
        ("domicilio", "/entrenador-personal-a-domicilio/", "A domicilio"),
        ("online", "/entrenamiento-personal-online/", "Online"),
        ("express", None, "Express"),
        ("electro", None, "Electrofitness"),
        ("nutricion", "/nutricion/", "Nutrición"),
        ("bioimpedancia", "/bioimpedancia/", "Bioimpedancia"),
        ("presoterapia", "/presoterapia/", "Presoterapia")],
        mini={"express": ("Entrenamiento Express", "Para agendas muy apretadas: sesiones pensadas para aprovechar al máximo el tiempo del que dispones. Habla con Jose sobre ese tiempo y el objetivo que quieres trabajar."),
              "electro": ("Electrofitness", "Entrenamiento con electroestimulación (EMS), siempre guiado por Jose. Consulta con él si esta modalidad es adecuada para ti.")}),
    "en": dict(label="Services", home="/en/personal-training/", cta="Ask Jose ↗", kicker="Training option",
               note="Ask Jose about the format and availability.", items=[
        ("personal", "/en/personal-training/", "Personal training"),
        ("domicilio", "/en/personal-trainer-at-home/", "At home"),
        ("online", "/en/online-personal-training/", "Online"),
        ("express", None, "Express"),
        ("electro", None, "Electrofitness"),
        ("nutricion", "/en/nutrition/", "Nutrition"),
        ("bioimpedancia", "/en/body-composition-analysis/", "Body composition"),
        ("presoterapia", "/en/pressotherapy/", "Pressotherapy")],
        mini={"express": ("Express Training", "For very tight schedules: sessions designed to make the most of the time you have. Talk to Jose about that time and the goal you want to work on."),
              "electro": ("Electrofitness", "Training with electrical muscle stimulation (EMS), always guided by Jose. Ask him whether this option is right for you.")}),
}


def svc_wrap(page, inner):
    """Cabecera común + barra de servicios + panel con el contenido de la página."""
    lang, key = lang_of(page), page["service"]
    c = SVC[lang]
    hero = (SRC / "partials" / f"servicios-hero.{lang}.html").read_text(encoding="utf-8")
    hero = hero.replace("{{tag}}", "h1" if key == "personal" else "h2")
    tabs = []
    for k, href, label in c["items"]:
        on = k == key
        target = href or f"#{k}"
        extra = ' data-mini="1"' if not href else ""
        tabs.append(f'<li><a class="svc-tab{" is-active" if on else ""}" href="{target}" data-svc="{k}"{extra}'
                    f'{" aria-current=\"page\"" if on else ""}><span>{html.escape(label)}</span><i aria-hidden="true">▾</i></a></li>')
    minis = "".join(
        f'<template id="svc-mini-{k}"><section class="section svc-mini"><div class="wrap"><div class="svc-mini-card">'
        f'<span class="label">{c["kicker"]}</span><h2>{html.escape(t)}</h2><p class="lead">{html.escape(d)}</p>'
        f'<div class="actions"><a class="btn" href="https://wa.me/{SITE["business"]["whatsapp"]}" rel="noopener">{c["cta"]}</a></div>'
        f'<p class="note">{c["note"]}</p></div></div></section></template>'
        for k, (t, d) in c["mini"].items())
    return (f'{hero}<nav class="svc-tabs" aria-label="{c["label"]}"><div class="wrap"><p class="svc-tabs-label">{c["label"]}</p>'
            f'<ul>{"".join(tabs)}</ul></div></nav>'
            f'<div class="svc-panel" id="servicio" data-svc="{key}">{inner}</div>{minis}')



def lang_of(page):
    return page.get("lang", "es")


# ---------------------------------------------------------------- páginas
def parse_page(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not m:
        raise SystemExit(f"{path}: falta la cabecera entre ---")
    meta = {}
    for line in m.group(1).splitlines():
        if line.strip() and not line.startswith("#"):
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    meta["body"] = m.group(2)
    meta["src"] = path.name
    for key in ("title", "description", "path"):
        if key not in meta:
            raise SystemExit(f"{path}: falta '{key}' en la cabecera")
    return meta


def out_file(url_path: str) -> Path:
    if url_path == "/404/":
        return OUT / "404.html"
    return OUT / url_path.strip("/") / "index.html" if url_path != "/" else OUT / "index.html"


def rel_href(target: str, from_path: str) -> str:
    """Convierte /ruta/ en ruta relativa con index.html (solo vista previa)."""
    if not PREVIEW:
        return target
    anchor = ""
    if "#" in target:
        target, anchor = target.split("#", 1)
        anchor = "#" + anchor
    depth = 0 if from_path in ("/", "/404/") else from_path.strip("/").count("/") + 1
    prefix = "../" * depth
    if target.endswith("/"):
        t = target.strip("/")
        return prefix + (t + "/" if t else "") + "index.html" + anchor
    return prefix + target.lstrip("/") + anchor


def localize_links(markup: str, from_path: str) -> str:
    return re.sub(
        r'(href|src)="(/[^"]*)"',
        lambda m: f'{m.group(1)}="{rel_href(m.group(2), from_path)}"',
        markup,
    )


# ---------------------------------------------------------------- schema
def person_id():
    return BASE + "/#jose-cano"


def business_id():
    return BASE + "/#fitroom"


def base_graph():
    p, b = SITE["person"], SITE["business"]
    person = {
        "@type": "Person",
        "@id": person_id(),
        "name": p["name"],
        "alternateName": p["alternate_name"],
        "jobTitle": p["job_title"],
        "disambiguatingDescription": p.get("nickname", ""),
        "description": p["description"],
        "url": BASE + "/jose-cano/",
        "image": BASE + "/img/fotos/jose-cano-retrato.webp",
        "award": p["awards"],
        "knowsAbout": ["Entrenamiento personal", "Biomecánica", "Nutrición deportiva", "Culturismo",
                       "Entrenamiento de fuerza", "Pérdida de grasa", "Recomposición corporal"],
        "hasCredential": [{"@type": "EducationalOccupationalCredential", "credentialCategory": "Máster",
                           "name": c} for c in p.get("credentials", [])],
        "worksFor": {"@id": business_id()},
        "sameAs": SITE["same_as_person"],
    }
    business = {
        "@type": ["ExerciseGym", "LocalBusiness"],
        "@id": business_id(),
        "name": b["name"],
        "url": BASE + "/",
        "logo": BASE + "/img/logo/fitroom-insignia-circulo.png",
        "image": [BASE + "/img/og-default.jpg", BASE + "/img/fotos/estudio-fitroom-panoramica.webp", BASE + "/img/fotos/estudio-fitroom-pesas.webp"],
        "telephone": b["phone"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": b["street"],
            "postalCode": b["postal_code"],
            "addressLocality": b["locality"],
            "addressRegion": b["region"],
            "addressCountry": b["country"],
        },
        "areaServed": f'{b["neighbourhood"]}, {b["locality"]}',
        "founder": {"@id": person_id()},
        "hasMap": b.get("maps_cid_url", b["maps_url"]),
        "sameAs": [SITE["social"]["instagram_fitroom"], "https://www.wikidata.org/wiki/Q142447854", "https://www.openstreetmap.org/node/14475296456"],
        "makesOffer": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s}}
            for s in b["services"]
        ],
    }
    if b.get("email"):
        business["email"] = b["email"]
    if b.get("hours"):
        business["openingHoursSpecification"] = [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": h["days"], "opens": h["opens"], "closes": h["closes"]}
            for h in b["hours"]]
    website = {
        "@type": "WebSite",
        "@id": BASE + "/#web",
        "url": BASE + "/",
        "name": SITE["site_name"],
        "inLanguage": SITE["lang"],
        "publisher": {"@id": business_id()},
    }
    return [website, business, person]


def book_node():
    bk = SITE["book"]
    return {
        "@type": "Book",
        "@id": BASE + "/libro-esos-malditos-5-kilos/#libro",
        "name": bk["name"],
        "alternativeHeadline": bk["subtitle"],
        "author": {"@id": person_id()},
        "publisher": {"@type": "Organization", "name": bk["publisher"]},
        "datePublished": bk["date"],
        "isbn": bk["isbn"],
        "numberOfPages": bk["pages"],
        "inLanguage": "es",
        "bookFormat": "https://schema.org/Paperback",
    }


def faq_node(body):
    items = re.findall(
        r'<details class="faq-item">\s*<summary>(.*?)</summary>\s*<div>(.*?)</div>\s*</details>',
        body, re.S)
    if not items:
        return None
    strip = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": strip(q),
             "acceptedAnswer": {"@type": "Answer", "text": strip(a)}}
            for q, a in items
        ],
    }


def page_schema(page):
    graph = base_graph()
    url = BASE + page["path"]
    webpage = {
        "@type": page.get("schema_type", "WebPage"),
        "@id": url + "#pagina",
        "url": url,
        "name": page["title"],
        "description": page["description"],
        "isPartOf": {"@id": BASE + "/#web"},
        "inLanguage": lang_of(page),
        "dateModified": TODAY,
    }
    if page.get("about") == "person":
        webpage["about"] = {"@id": person_id()}
        webpage["mainEntity"] = {"@id": person_id()}
    elif page.get("about") == "business":
        webpage["about"] = {"@id": business_id()}
    graph.append(webpage)
    if page["path"] not in ("/", "/en/"):
        crumbs = [(T[lang_of(page)]["home"], BASE + ("/en/" if lang_of(page) == "en" else "/"))]
        if page.get("parent"):
            crumbs.append((page["parent"][1], BASE + page["parent"][0]))
        crumbs.append((page.get("breadcrumb", page["title"]), url))
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": n, "item": u}
                for i, (n, u) in enumerate(crumbs)],
        })
    if page.get("article"):
        a = page["article"]
        graph.append({
            "@type": "BlogPosting",
            "@id": url + "#articulo",
            "headline": a["title"],
            "description": a["description"],
            "datePublished": a["date"],
            "dateModified": a.get("updated", a["date"]),
            "image": BASE + "/img/fotos/" + a["image"],
            "author": {"@id": person_id()},
            "publisher": {"@id": business_id()},
            "mainEntityOfPage": {"@id": url + "#pagina"},
            "inLanguage": "es",
            **({"citation": [u for _, u in a["sources"]]} if a.get("sources") else {}),
        })
    if page.get("schema") == "book":
        graph.append(book_node())
    faq = faq_node(page["body"])
    if faq:
        graph.append(faq)
    data = {"@context": "https://schema.org", "@graph": graph}
    return json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")



# ---------------------------------------------------------------- plantilla
def lang_switch(current, lang):
    other = ALT_LANG.get(current)
    es_href = current if lang == "es" else (other or "/")
    en_href = current if lang == "en" else (other or "/en/")
    cur = ' aria-current="true"'
    return (f'<div class="lang-switch" role="group" aria-label="{T[lang]["lang_label"]}">'
            f'<a href="{es_href}" hreflang="es" lang="es"{cur if lang == "es" else ""}>ES</a>'
            f'<a href="{en_href}" hreflang="en" lang="en"{cur if lang == "en" else ""}>EN</a></div>')


def es_hint(href, lang):
    """En la versión inglesa, marca los enlaces al blog (solo en español)."""
    return ' hreflang="es"' if lang == "en" and href.startswith("/blog/") else ""


def header(current, lang="es", nav_current=None):
    t = T[lang]
    cur = ' aria-current="page"'
    nav_current = nav_current or current
    links = "".join(
        f'<li><a href="{href}"{cur if href == nav_current else ""}{es_hint(href, lang)}>{label}</a></li>'
        for href, label in (NAV_EN if lang == "en" else NAV))
    wa = SITE["business"]["whatsapp"]
    home = "/en/" if lang == "en" else "/"
    return f'''<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="{home}" aria-label="{t["brand_label"]}">
      <img src="/img/logo/fitroom-insignia-circulo.svg" alt="FITROOM by Jose Cano" width="54" height="54">
      <span class="brand-place">Barrio de Salamanca</span>
    </a>
    <nav class="main-nav" aria-label="{t["nav_label"]}">
      <input type="checkbox" id="menu-toggle" class="menu-toggle" aria-label="{t["menu"]}">
      <label for="menu-toggle" class="menu-button"><span></span><span></span><span></span></label>
      <ul>{links}</ul>
    </nav>
    {lang_switch(current, lang)}
    <a class="header-cta" href="https://wa.me/{wa}" rel="noopener">{t["cta"]}</a>
  </div>
</header>'''


def footer(lang="es"):
    b, s, t = SITE["business"], SITE["social"], T[lang]
    nav = "".join(f'<li><a href="{h}"{es_hint(h, lang)}>{l}</a></li>' for h, l in (FOOTER_NAV_EN if lang == "en" else FOOTER_NAV))
    legal = "".join(f'<li><a href="{h}">{l}</a></li>' for h, l in (LEGAL_EN if lang == "en" else LEGAL))
    year = dt.date.today().year
    return f'''<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <img src="/img/logo/fitroom-insignia-circulo.svg" alt="FITROOM by Jose Cano" width="96" height="96">
      <span class="brand-place">Barrio de Salamanca · Madrid</span>
      <p>{t["footer_tag"]}</p>
    </div>
    <div>
      <h2 class="footer-title">{t["visit"]}</h2>
      <address>
        <strong>{b["name"]}</strong><br>
        {b["street"]}<br>
        {b["postal_code"]} {b["locality"]}<br>
        <a href="tel:{b["phone"]}">{b["phone_display"]}</a>
      </address>
      <p><a href="{b["maps_url"]}" rel="noopener">{t["directions"]}</a></p>
    </div>
    <div>
      <h2 class="footer-title">{t["web"]}</h2>
      <ul class="footer-links">{nav}</ul>
    </div>
    <div>
      <h2 class="footer-title">{t["follow"]}</h2>
      <ul class="footer-links">
        <li><a href="{s["instagram_jose"]}" rel="noopener me">Instagram @josecano_trainer</a></li>
        <li><a href="{s["instagram_fitroom"]}" rel="noopener">Instagram @fitroombyjosecano</a></li>
      </ul>
      <ul class="footer-links legal">{legal}</ul>
    </div>
  </div>
  <div class="wrap footer-bottom muted">© {year} {b["name"]} · Madrid</div>
</footer>'''


def render(page):
    path = page["path"]
    url = BASE + path
    title = page["title"]
    desc = page["description"]
    og_img = BASE + page.get("og_image", "/img/og-default.jpg")
    robots = "noindex, follow" if page.get("noindex") == "true" else "index, follow, max-image-preview:large"
    canonical = "" if path == "/404/" else f'<link rel="canonical" href="{url}">'
    lang = lang_of(page)
    t = T[lang]
    other = ALT_LANG.get(path)
    if other and page.get("noindex") != "true":
        es_u = BASE + (path if lang == "es" else other)
        en_u = BASE + (other if lang == "es" else path)
        canonical += (f'\n<link rel="alternate" hreflang="es" href="{es_u}">'
                      f'\n<link rel="alternate" hreflang="en" href="{en_u}">'
                      f'\n<link rel="alternate" hreflang="x-default" href="{es_u}">')
    main_html = (page["body"].strip().replace("{{tour_360}}", html.escape(SITE["business"]["tour_360"]))
                 .replace("{{blog_cards}}", blog_cards(ARTICLES[:3])).replace("{{google_reviews}}", google_reviews(lang))
                 + "\n" + related_block(page))
    if page.get("service"):
        main_html = svc_wrap(page, main_html)
    doc = f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="{robots}">
{canonical}
<meta property="og:type" content="website">
<meta property="og:locale" content="{t["locale"]}">
<meta property="og:site_name" content="{html.escape(SITE["site_name"])}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#f5f0e8">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/inter-400.woff" as="font" type="font/woff" crossorigin>
<link rel="preload" href="/fonts/inter-700.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/site.js" defer></script>
<script type="application/ld+json">
{page_schema(page)}
</script>
</head>
<body class="page-{page["src"].replace(".html", "")}" data-tour="{html.escape(SITE["business"]["tour_360"])}">
<a class="skip" href="#contenido">{t["skip"]}</a>
{header(path, lang, SVC[lang]["home"] if page.get("service") else None)}
<main id="contenido">
{main_html}
</main>
{footer(lang)}
<dialog class="detail" id="detail-dialog" aria-labelledby="dialog-title"><button class="dialog-close" type="button" aria-label="{t["close"]}">✕</button><div class="dialog-inner"><p class="eyebrow" id="dialog-kicker"></p><h2 id="dialog-title"></h2><div id="dialog-body"></div></div></dialog>
</body>
</html>
'''
    return localize_links(doc, path)



# Texto alternativo de cada foto (para Google y para quien usa lector de pantalla)
ALT = {
    "jose-cano-entrenamiento-gimnasio.webp": "Jose Cano, entrenador personal y Campeón del Mundo de culturismo, entrenando con los brazos cruzados en el gimnasio",
    "estudio-fitroom-panoramica.webp": "Sala de entrenamiento de FITROOM by Jose Cano, en la calle Lagasca del Barrio de Salamanca",
    "estudio-fitroom-ventanal.webp": "Ventanales y zona de entrenamiento del estudio FITROOM en Madrid",
    "estudio-fitroom-pesas.webp": "Mancuernas y material de fuerza en el estudio de entrenamiento personal FITROOM",
    "estudio-fitroom-balcon.webp": "Balcón y luz natural del estudio FITROOM, en el Barrio de Salamanca",
    "estudio-fitroom-pasillo.webp": "Pasillo de trofeos de Jose Cano en el estudio FITROOM",
    "jose-cano-estudio.webp": "Jose Cano, entrenador personal, en su estudio FITROOM de Madrid",
    "jose-cano-retrato.webp": "Jose Cano sonriendo en FITROOM, con camiseta del estudio",
    "jose-cano-brazos-cruzados.webp": "Jose Cano, entrenador personal y Campeón del Mundo de culturismo, con los brazos cruzados",
    "jose-cano-trofeos.webp": "Jose Cano sentado en el pasillo de trofeos de FITROOM",
    "jose-cano-competicion.webp": "Fotografía de archivo de Jose Cano en su etapa de competición de culturismo",
    "jose-cano-libro.webp": "Jose Cano con su libro «Esos malditos 5 kilos»",
    "jose-cano-gimnasio.webp": "Jose Cano, entrenador personal, con sudadera roja en el gimnasio",
    "jose-cano-culturismo-archivo-sepia.webp": "Jose Cano posando al aire libre en su etapa de culturista",
    "estudio-fitroom-recibidor.webp": "Recibidor y pasillo del estudio FITROOM, en la calle Lagasca de Madrid",
    "jose-cano-espalda-culturismo.webp": "Espalda de Jose Cano, Campeón del Mundo de culturismo",
    "jose-cano-archivo-rueda.webp": "Jose Cano empujando una gran rueda de hierro en una foto de archivo",
    "jose-cano-lancome-plato.webp": "Jose Cano en el plató de una entrevista para Lancôme",
    "jose-cano-cope-libro.webp": "Jose Cano en COPE con su libro «Esos malditos 5 kilos»",
    "estudio-fitroom-maquinas.webp": "Máquina de piernas, taquillas y espejos del estudio de entrenamiento personal FITROOM, en el Barrio de Salamanca",
    "jose-cano-culturista-bn-locomotora.webp": "Jose Cano, Campeón del Mundo de culturismo, posando junto a una locomotora antigua",
    "estudio-fitroom-discos.webp": "Discos de pesas, gomas elásticas y cartel de culturismo en el estudio FITROOM de Jose Cano, en Madrid",
    "estudio-fitroom-navidad.webp": "Árbol de Navidad nevado bajo el letrero FITROOM en la entrada del estudio de entrenamiento personal de Jose Cano, en el Barrio de Salamanca",
    "jose-cano-explicando-ejercicio-fitroom.webp": "Jose Cano explicando un ejercicio junto a una máquina de su estudio de entrenamiento personal FITROOM, en el Barrio de Salamanca",
    "estudio-fitroom-bancos.webp": "Bancos de musculación, mueble de mancuernas y pesas rusas sobre la chimenea en el estudio de entrenamiento personal FITROOM, en el Barrio de Salamanca",
    "estudio-fitroom-bicicleta.webp": "Bicicleta estática, banco y mancuernas junto al balcón del estudio de entrenamiento personal FITROOM, en el Barrio de Salamanca",
    "estudio-fitroom-trx.webp": "Máquina de poleas con cintas de suspensión, agarres, bosu y columna de pesas en el estudio de entrenamiento personal FITROOM, en el Barrio de Salamanca",
}


# Encuadre de cada foto cuando se recorta (tarjetas del blog): la cara de Jose siempre visible
FOCUS = {
    "jose-cano-explicando-ejercicio-fitroom.webp": "50% 35%",
    "jose-cano-retrato.webp": "50% 0%",
    "jose-cano-libro.webp": "50% 22%",
    "jose-cano-estudio.webp": "92% 40%",
    "jose-cano-trofeos.webp": "80% 72%",
    "jose-cano-brazos-cruzados.webp": "50% 0%",
    "jose-cano-gimnasio.webp": "50% 15%",
    "jose-cano-culturismo-archivo-sepia.webp": "50% 15%",
    "jose-cano-espalda-culturismo.webp": "55% 30%",
    "jose-cano-archivo-rueda.webp": "50% 25%",
    "jose-cano-lancome-plato.webp": "45% 45%",
    "jose-cano-cope-libro.webp": "50% 25%",
    "jose-cano-culturista-bn-locomotora.webp": "50% 20%",
    "estudio-fitroom-navidad.webp": "50% 17%",
    "jose-cano-entrenamiento-gimnasio.webp": "50% 0%",
    "jose-cano-libro.webp": "50% 20%",
    "jose-cano-retrato.webp": "50% 30%",
}


def focus_style(name):
    pos = FOCUS.get(name)
    return f' style="object-position:{pos}"' if pos else ""


def alt_for(name):
    return html.escape(ALT.get(name, "Jose Cano · FITROOM, entrenamiento personal en Madrid"))



def google_reviews(lang="es"):
    """Bloque con reseñas reales de Google (texto literal, nombre abreviado) y enlaces a la ficha."""
    t = T[lang]
    g = SITE.get("google_reviews")
    if not g:
        return ""
    def card(r, dup=False):
        hidden = ' aria-hidden="true"' if dup else ""
        return (f'<figure class="g-review"{hidden}><div class="g-stars" aria-label="{t["stars"]}">★★★★★</div>'
                f'<blockquote lang="es">{html.escape(r["text"])}</blockquote><figcaption>{html.escape(r["name"])} <span>{t["rev_tag"]}</span></figcaption></figure>')
    items = "".join(card(r) for r in g["items"]) + "".join(card(r, True) for r in g["items"])
    return f'''<section class="section g-reviews">
  <div class="wrap">
    <div class="section-intro" data-reveal>
      <div><p class="eyebrow">{t["rev_eyebrow"]}</p><h2>{g["rating"] if lang == "es" else g["rating"].replace(",", ".")} <span class="accent">{t["rev_of"]}</span></h2></div>
      <p class="g-links"><a class="pill" href="{g["url"]}" rel="noopener">{t["rev_all"]}</a> <a class="text-link" href="{g["write_url"]}" rel="noopener">{t["rev_write"]}</a></p>
    </div>
    <div class="celeb-carousel g-carousel" data-carousel>
      <div class="celeb-viewport" tabindex="0" aria-label="{t["rev_label"]}"><div class="celeb-track">{items}</div></div>
      <button class="celeb-nav prev" type="button" aria-label="{t["rev_prev"]}">←</button><button class="celeb-nav next" type="button" aria-label="{t["rev_next"]}">→</button>
    </div>
  </div>
</section>'''

def related_block(page):
    """Tarjetas «También te puede interesar» con enlaces a otras páginas de la web."""
    paths = [x.strip() for x in page.get("related", "").split(",") if x.strip()]
    cards = []
    for rp in paths:
        target = PAGE_INDEX.get(rp)
        if not target:
            raise SystemExit(f"Enlace relacionado roto en {page['path']}: {rp}")
        name = target.get("breadcrumb", target["title"])
        cards.append(f'<a class="related-card" href="{rp}"><span class="related-name">{html.escape(name)}</span>'
                     f'<span class="related-desc">{html.escape(target.get("teaser", target["description"]))}</span>'
                     f'<span class="related-go">Ver más ↗</span></a>')
    if not cards:
        return ""
    t = T[lang_of(page)]
    cards = [c.replace("Ver más ↗", t["more"]) for c in cards]
    return (f'<section class="section-tight related"><div class="wrap"><p class="eyebrow">{t["related"]}</p>'
            f'<div class="related-grid">{"".join(cards)}</div></div></section>')


def inline_links(text):
    """*texto* → cursiva (solo títulos cortos, p. ej. *Agenda en forma*);
    [texto](/ruta/) dentro de los artículos del blog → enlace interno;
    [texto](https://…) → enlace a una fuente externa (se abre en otra pestaña)."""
    text = re.sub(r"\*([^*\n]+)\*", r"<em>\1</em>", text)  # *título* → cursiva corta
    text = re.sub(r"\[([^\]]+)\]\((/[^)\s]*)\)", r'<a href="\2">\1</a>', text)
    return re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)",
                  r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)


def sources_block(a):
    """Lista «Fuentes» al final del artículo (campo sources: [[texto, url], …])."""
    src = a.get("sources") or []
    if not src:
        return ""
    items = "".join(f'<li><a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(t)}</a></li>'
                    for t, u in src)
    return f'<div class="sources"><p class="eyebrow">Fuentes</p><ul>{items}</ul></div>'


PAGE_INDEX = {}

# ---------------------------------------------------------------- blog
def fecha(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} de {MONTHS[int(m) - 1]} de {y}"


def blog_cards(articles):
    cards = "".join(
        f'''<a class="blog-card" href="/blog/{a["slug"]}/" data-reveal>
        <img src="/img/fotos/{a["image"]}" alt="{alt_for(a["image"])}" loading="lazy"{focus_style(a["image"])}>
        <div><span class="eyebrow">{html.escape(a["category"])}</span><h3>{html.escape(a["title"])}</h3>
        <p>{html.escape(a["description"])}</p><span class="read">Leer artículo ↗</span></div></a>'''
        for a in articles)
    return f'<div class="blog-grid">{cards}</div>'


def blog_pages():
    index_body = f'''<section class="page-hero">
  <div class="wrap">
    <h1><span class="h1-kw">Blog de entrenamiento, nutrición y hábitos</span> El blog <span class="accent">de Jose.</span></h1>
    <p class="lead">Entrenamiento, nutrición y hábitos, contados por Jose Cano desde su estudio del Barrio de Salamanca.</p>
  </div>
</section>
<section class="section"><div class="wrap">{blog_cards(ARTICLES)}</div></section>'''
    pages = [{"title": "Blog de Jose Cano: entrenamiento, nutrición y hábitos",
              "description": "Artículos de Jose Cano, entrenador personal en el Barrio de Salamanca: entrenamiento personalizado, fitness en Madrid, nutrición y hábitos saludables.",
              "path": "/blog/", "breadcrumb": "Blog", "teaser": "Artículos de Jose sobre entrenamiento, nutrición y hábitos.", "schema_type": "CollectionPage",
              "priority": "0.6", "body": index_body, "src": "blog.html"}]
    for a in ARTICLES:
        parts, in_list = [], False
        for tag, text in a["blocks"]:
            t = inline_links(html.escape(text))
            if tag == "li":
                if not in_list:
                    parts.append("<ul>"); in_list = True
                parts.append(f"<li>{t}</li>")
                continue
            if in_list:
                parts.append("</ul>"); in_list = False
            parts.append(f"<{tag}>{t}</{tag}>")
        if in_list:
            parts.append("</ul>")
        note = ""  # Jose (15/12/2026): sin avisos de «consulta a tu médico» en los artículos
        body = f'''<section class="article-hero page-hero">
  <div class="wrap">
    <p class="eyebrow"><a href="/blog/">El blog de Jose</a> · {html.escape(a["category"])}</p>
    <h1>{html.escape(a["title"])}</h1>
    <p class="article-meta">Jose Cano · {fecha(a["date"])}{(" · Actualizado el " + fecha(a["updated"])) if a.get("updated") else ""}</p>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <figure class="article-cover"><img src="/img/fotos/{a["image"]}" alt="{alt_for(a["image"])}">{'<span class="photo-tag">Fotografía propia del estudio FITROOM</span>' if a["image"].startswith("estudio-fitroom") else ""}</figure>
    <article class="article-body">
      {"".join(parts)}
      {sources_block(a)}
      {note}
      <div class="article-cta">
        <h2>¿Entrenamos juntos?</h2>
        <p>Cuéntale a Jose tu objetivo y te propondrá un plan a tu medida en FITROOM, en el Barrio de Salamanca.</p>
        <div class="actions"><a class="pill warm" href="https://wa.me/{SITE["business"]["whatsapp"]}" rel="noopener">Habla con Jose ↗</a><a class="text-link" href="/blog/">Más artículos ↗</a></div>
      </div>
    </article>
  </div>
</section>'''
        pages.append({"related": ",".join(a.get("related", [])),
                      "title": f'{a["title"]} | Jose Cano' if len(a["title"]) + 12 <= 60 else a["title"], "description": a["description"],
                      "path": f'/blog/{a["slug"]}/', "breadcrumb": a["title"], "parent": ("/blog/", "Blog"),
                      "schema_type": "WebPage", "priority": "0.5", "body": body, "src": "articulo.html",
                      "article": a})
    return pages


# ---------------------------------------------------------------- archivos extra
def sitemap(pages):
    rows = []
    for p in pages:
        if p.get("noindex") == "true" or p["path"] == "/404/":
            continue
        alt = ""
        other = ALT_LANG.get(p["path"])
        if other:
            es, en = (other, p["path"]) if p["path"].startswith("/en/") else (p["path"], other)
            alt = (f'<xhtml:link rel="alternate" hreflang="es" href="{BASE}{es}"/>'
                   f'<xhtml:link rel="alternate" hreflang="en" href="{BASE}{en}"/>'
                   f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}{es}"/>')
        rows.append(
            f"  <url><loc>{BASE}{p['path']}</loc>{alt}<lastmod>{TODAY}</lastmod>"
            f"<priority>{p.get('priority', '0.6')}</priority></url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def robots():
    return f"""# josecanotrainer.com
# Buscadores y asistentes de IA son bienvenidos.
User-agent: *
Allow: /
Disallow: /c/
Disallow: /estadisticas-clics/

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: {BASE}/sitemap.xml
"""



def image_size(path: Path):
    """Ancho y alto de una imagen WebP, PNG o JPEG (solo biblioteca estándar)."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if kind == b"VP8 ":
            return int.from_bytes(data[26:28], "little") & 0x3FFF, int.from_bytes(data[28:30], "little") & 0x3FFF
        if kind == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1; continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
            i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    return None

def add_image_sizes(markup: str) -> str:
    def fix(m):
        tag = m.group(0)
        if " width=" in tag:
            return tag
        src = re.search(r'src="/([^"]+)"', tag)
        size = image_size(SRC / "static" / src.group(1)) if src else None
        if not size:
            return tag
        return tag[:-1].rstrip("/").rstrip() + f' width="{size[0]}" height="{size[1]}">'
    return add_srcset(re.sub(r"<img\b[^>]*>", fix, markup))


def add_srcset(markup: str) -> str:
    """Versiones ligeras de cada foto (img/fotos/m/NOMBRE-640.webp y -1000.webp) para móviles."""
    def fix(m):
        tag = m.group(0)
        if PREVIEW:  # la vista previa local usa rutas relativas: solo la foto original
            ds = re.search(r' data-sizes="[^"]+"', tag)
            return tag.replace(ds.group(0), "") if ds else tag
        if "srcset=" in tag:
            return tag
        src = re.search(r'src="(/img/fotos/)([^"/]+)\.webp"', tag)
        if not src:
            return tag
        base, name = src.group(1), src.group(2)
        full = image_size(SRC / "static" / "img" / "fotos" / f"{name}.webp")
        if not full:
            return tag
        parts = [f"{base}m/{name}-{w}.webp {w}w" for w in (640, 820, 1000)
                 if (SRC / "static" / "img" / "fotos" / "m" / f"{name}-{w}.webp").exists()]
        if not parts:
            return tag
        parts.append(f"{base}{name}.webp {full[0]}w")
        ds = re.search(r' data-sizes="([^"]+)"', tag)
        sizes = ds.group(1) if ds else "(max-width: 760px) 100vw, 50vw"
        if ds:
            tag = tag.replace(ds.group(0), "")
        return tag[:-1].rstrip("/").rstrip() + f' srcset="{", ".join(parts)}" sizes="{sizes}">'
    return re.sub(r"<img\b[^>]*>", fix, markup)

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "static", OUT)
    pages = [parse_page(p) for p in sorted((SRC / "pages").glob("*.html"))] + blog_pages()
    for p in sorted((SRC / "pages-en").glob("*.html")):
        pg = parse_page(p)
        pg["lang"] = "en"
        pages.append(pg)
        if pg.get("alt"):
            ALT_LANG[pg["path"]] = pg["alt"]
            ALT_LANG[pg["alt"]] = pg["path"]
    PAGE_INDEX.update({p["path"]: p for p in pages})
    seen = set()
    for page in pages:
        if page["path"] in seen:
            raise SystemExit(f"Ruta repetida: {page['path']}")
        seen.add(page["path"])
        f = out_file(page["path"])
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(add_image_sizes(render(page)), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(sitemap(pages), encoding="utf-8")
    (OUT / "robots.txt").write_text(robots(), encoding="utf-8")
    print(f"{len(pages)} páginas generadas en {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
