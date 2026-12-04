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
    ("/entrenamiento-personal/", "Entrenamiento"),
    ("/nutricion/", "Nutrición"),
    ("/bioimpedancia/", "Bioimpedancia"),
    ("/presoterapia/", "Presoterapia"),
    ("/prensa/", "Prensa"),
    ("/contacto/", "Contacto"),
]
FOOTER_NAV = NAV[:1] + [("/palmares/", "Palmarés")] + NAV[1:6] + [
    ("/libro-esos-malditos-5-kilos/", "Libro")] + NAV[6:]
LEGAL = [
    ("/aviso-legal/", "Aviso legal"),
    ("/privacidad/", "Privacidad"),
    ("/cookies/", "Cookies"),
]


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
        "image": [BASE + "/img/og-default.png", BASE + "/img/fotos/jose-entrenando-clienta.webp", BASE + "/img/fotos/estudio-clienta.webp"],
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
        "hasMap": b["maps_url"],
        "sameAs": [SITE["social"]["instagram_fitroom"]],
        "makesOffer": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s}}
            for s in b["services"]
        ],
    }
    if b.get("email"):
        business["email"] = b["email"]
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
        "inLanguage": SITE["lang"],
        "dateModified": TODAY,
    }
    if page.get("about") == "person":
        webpage["about"] = {"@id": person_id()}
        webpage["mainEntity"] = {"@id": person_id()}
    elif page.get("about") == "business":
        webpage["about"] = {"@id": business_id()}
    graph.append(webpage)
    if page["path"] != "/":
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Inicio", "item": BASE + "/"},
                {"@type": "ListItem", "position": 2,
                 "name": page.get("breadcrumb", page["title"]), "item": url},
            ],
        })
    if page.get("schema") == "book":
        graph.append(book_node())
    faq = faq_node(page["body"])
    if faq:
        graph.append(faq)
    data = {"@context": "https://schema.org", "@graph": graph}
    return json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")


INTRO = """<div class="intro" aria-hidden="true">
  <svg class="intro-mark" viewBox="0 0 512 160" fill="none" stroke="currentColor" stroke-width="3">
    <rect x="136" y="65" width="240" height="30" rx="6"/>
    <rect x="102" y="5" width="34" height="150" rx="5"/><rect x="376" y="5" width="34" height="150" rx="5"/>
    <rect x="70" y="28" width="26" height="104" rx="5"/><rect x="416" y="28" width="26" height="104" rx="5"/>
    <rect x="44" y="57" width="20" height="46" rx="5"/><rect x="448" y="57" width="20" height="46" rx="5"/>
  </svg>
  <p class="intro-word">FITROOM</p>
  <p class="intro-by">by <em>Jose Cano</em></p>
  <p class="intro-place">Barrio de Salamanca · Madrid</p>
</div>"""

# ---------------------------------------------------------------- plantilla
def header(current):
    cur = ' aria-current="page"'
    links = "".join(
        f'<li><a href="{href}"{cur if href == current else ""}>{label}</a></li>'
        for href, label in NAV)
    wa = SITE["business"]["whatsapp"]
    return f'''<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="FITROOM by Jose Cano, Barrio de Salamanca. Inicio">
      <img src="/img/logo/fitroom-insignia-circulo.svg" alt="FITROOM by Jose Cano" width="58" height="58">
      <span class="brand-place">Barrio de Salamanca</span>
    </a>
    <nav class="main-nav" aria-label="Principal">
      <input type="checkbox" id="menu-toggle" class="menu-toggle" aria-label="Abrir menú">
      <label for="menu-toggle" class="menu-button"><span></span><span></span><span></span></label>
      <ul>{links}</ul>
    </nav>
    <a class="header-cta" href="https://wa.me/{wa}" rel="noopener">Reserva tu sesión</a>
  </div>
</header>'''


def footer():
    b, s = SITE["business"], SITE["social"]
    nav = "".join(f'<li><a href="{h}">{l}</a></li>' for h, l in FOOTER_NAV)
    legal = "".join(f'<li><a href="{h}">{l}</a></li>' for h, l in LEGAL)
    year = dt.date.today().year
    return f'''<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <img src="/img/logo/fitroom-insignia-circulo.svg" alt="FITROOM by Jose Cano" width="96" height="96">
      <span class="brand-place">Barrio de Salamanca · Madrid</span>
      <p>Estudio privado de entrenamiento personal, nutrición, bioimpedancia y presoterapia.</p>
    </div>
    <div>
      <h2 class="footer-title">Visítanos</h2>
      <address>
        <strong>{b["name"]}</strong><br>
        {b["street"]}<br>
        {b["postal_code"]} {b["locality"]}<br>
        <a href="tel:{b["phone"]}">{b["phone_display"]}</a>
      </address>
      <p><a href="{b["maps_url"]}" rel="noopener">Cómo llegar ↗</a></p>
    </div>
    <div>
      <h2 class="footer-title">La web</h2>
      <ul class="footer-links">{nav}</ul>
    </div>
    <div>
      <h2 class="footer-title">Síguenos</h2>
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
    og_img = BASE + page.get("og_image", "/img/og-default.png")
    robots = "noindex, follow" if page.get("noindex") == "true" else "index, follow, max-image-preview:large"
    canonical = "" if path == "/404/" else f'<link rel="canonical" href="{url}">'
    doc = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="{robots}">
{canonical}
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<meta property="og:site_name" content="{html.escape(SITE["site_name"])}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0e0d0c">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/bodoni-moda.woff" as="font" type="font/woff" crossorigin>
<link rel="preload" href="/fonts/jost.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/site.js" defer></script>
<script>try{{if(sessionStorage.getItem("fr-intro"))document.documentElement.classList.add("no-intro");sessionStorage.setItem("fr-intro","1")}}catch(e){{}}</script>
<script type="application/ld+json">
{page_schema(page)}
</script>
</head>
<body class="page-{page["src"].replace(".html", "")}{" has-intro" if path == "/" else ""}">
{INTRO if path == "/" else ""}<a class="skip" href="#contenido">Saltar al contenido</a>
{header(path)}
<main id="contenido">
{page["body"].strip().replace("{{tour_360}}", html.escape(SITE["business"]["tour_360"]))}
</main>
{footer()}
</body>
</html>
'''
    return localize_links(doc, path)


# ---------------------------------------------------------------- archivos extra
def sitemap(pages):
    rows = []
    for p in pages:
        if p.get("noindex") == "true" or p["path"] == "/404/":
            continue
        rows.append(
            f"  <url><loc>{BASE}{p['path']}</loc><lastmod>{TODAY}</lastmod>"
            f"<priority>{p.get('priority', '0.6')}</priority></url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def robots():
    return f"""# josecanotrainer.com
# Buscadores y asistentes de IA son bienvenidos.
User-agent: *
Allow: /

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


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "static", OUT)
    pages = [parse_page(p) for p in sorted((SRC / "pages").glob("*.html"))]
    seen = set()
    for page in pages:
        if page["path"] in seen:
            raise SystemExit(f"Ruta repetida: {page['path']}")
        seen.add(page["path"])
        f = out_file(page["path"])
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(render(page), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(sitemap(pages), encoding="utf-8")
    (OUT / "robots.txt").write_text(robots(), encoding="utf-8")
    print(f"{len(pages)} páginas generadas en {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
