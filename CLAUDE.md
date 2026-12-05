# josecanotrainer.com — instrucciones para Claude y otros agentes

Web oficial de **Jose Cano**, entrenador personal, y de su estudio **FITROOM by Jose Cano** (Madrid).
El propietario es Jose Cano (cuenta de GitHub `josecano160`). Escríbele siempre en español, con lenguaje sencillo: no es programador.

## Cómo está hecha
- Web estática generada por `build.py` (Python 3, sin dependencias).
- `src/pages/*.html`: una página por archivo. Cabecera entre `---` (title, description, path, breadcrumb, priority, schema_type, about, schema, noindex) y después el HTML del contenido.
- `src/site.json`: datos oficiales (nombre, dirección, teléfono, redes, premios, libro). Cambiarlos aquí y no repetidos a mano.
- `src/static/`: CSS, logos, iconos, `llms.txt`. Se copia tal cual a `public/`.
- `public/`: resultado que publica **GitHub Pages** (flujo `.github/workflows/pages.yml`, dominio en `src/static/CNAME`). **Se sube al repositorio**: ejecuta siempre `python3 build.py` antes de hacer commit.
- `python3 build.py --preview` crea `preview/` con enlaces relativos para verla sin servidor (no se sube).
- Datos estructurados (JSON-LD), sitemap.xml y robots.txt los genera `build.py`. Las preguntas en `<details class="faq-item">` se convierten solas en FAQPage.

## Reglas de contenido (importante)
1. **No inventes datos.** Títulos, fechas, precios, horarios, clientes y titulaciones solo si están en `src/site.json`, en esta guía o si Jose los confirma. Lo que falte se marca con `<span class="pending">…</span>` (se ve en amarillo) y se le pregunta.
2. **Datos oficiales (NAP), siempre idénticos:** FITROOM by Jose Cano · Calle de Lagasca, 5, 1.º dcha., 28001 Madrid · 666 51 72 24 · WhatsApp 34666517224.
3. **Palmarés oficial** (confirmado por Jose, federaciones IFBB y WABBA): Campeón del Mundo y Míster Universo 2003; Campeón del Mundo Senior y Máster (así quiere Jose que se presente en titulares, sin fecha); Campeón de Europa Máster 2021; Mr. Olympia Máster (Portugal) 2021; Subcampeón del Mundo 2006 (Esparta) y 2009 (Praga); finalista mundial 1993 Seúl, 1994 Kuala Lumpur, 1995 Shanghái, 1996 Ammán; Subcampeón de Europa 1999 (Madrid); Campeón del Mediterráneo 1999 (El Cairo); Campeón de España 1993, 1995, 1996, 2003 y 2020 (Máster); 4 veces subcampeón de España; Campeón de España de halterofilia 1981; Opens Villa de Madrid, Fit Fort, Canarias, Eusebio Esteban; Campeón de Andalucía 1993; Campeón de Sevilla 1991 y 1993. Medalla de Oro AEPI 2017.
4. **Reconocimientos que sí se pueden usar** (confirmados por Jose): «el entrenador de los famosos» (apodo de la prensa), «mejor entrenador personal 2018 y 2019 (diario 20minutos)», «más de 30 años de experiencia como entrenador personal», «entrenador de referencia para personalidades del espectáculo y altos cargos ejecutivos» y «Máster en Entrenamiento Personal, Biomecánica y Nutrición (Universidad de Florida)». No añadas otros superlativos sin prueba. Famosos que Jose autoriza nombrar (4/12/2026): Raúl González Blanco (Real Madrid), Alejandro Sanz, Ana de Armas, Bertín Osborne, Fabiola y Eugenia Osborne, Hugo Silva, Ivonne Reyes, Norma Duval, Loles León, Eduardo Casanova, Ana Polvorosa, Jesús del Río, Álex de la Iglesia, Carlos Herrera, Fran Murcia, Juan Delgado, Alba Carrillo y Jesús Olmedo; en fotos también Pablo Motos, Mónica Martínez, Maite Medina, Lucía Palacios y Digna Luz Murillo. A nadie más sin permiso. No repetir fotos entre secciones ni páginas (salvo la miniatura de cada artículo). Empresas de altos cargos (sin nombres de personas): Endesa, TVE, Hyatt Hoteles, Revel, Deloitte, Cremades & Calvo-Sotelo, King & Wood Mallesons, Jones Day, Renfe, Indra, Bank of America, Abante, CRUE, Top Gestión, Skinny Louie. Reseñas de Google: solo la nota, sin el número de reseñas.
8. **Público objetivo:** personas de alto standing (ejecutivos, abogados, arquitectos, empresarios, famosos). Tono elegante y sobrio; resaltar discreción, trato exclusivo uno a uno, agenda flexible y la ubicación en el Barrio de Salamanca (calle Lagasca, entorno de Serrano y Claudio Coello, junto al Retiro).
5. **Salud:** sin promesas médicas. Presoterapia y nutrición llevan su aviso de consultar al médico.
6. **Webs que NO son oficiales:** josecano.fitness (antigua agencia), josecanopersonaltrainer.com, X @josecanoentrena. No enlazarlas. josecanofitnesscoach.com es una landing de campañas de Instagram.
7. Tuteo, tono cercano y profesional. Español de España.

9. **Servicios y modalidades** (dossier de Jose): entrenamiento personal 1:1 (en el estudio, a domicilio o por videoconferencia; solo o en pareja), asesoramiento nutricional, bioimpedancia y presoterapia. Horarios flexibles, también fines de semana. **Nunca publicar precios.**
10. **Diseño:** versión «Perla» de la web modelo (fitroom-presentacion-jose…vercel.app/version-b.html): luminosa, marfil, cobre y cristal claro. La estructura de la portada sigue el modelo: recorrido de 5 tarjetas que suben desde abajo (Inicio, Trayectoria, Estudio, Entrenamiento, Más de Jose), currículum en timeline con desplegable «Todo su currículum», «Pasa. Este es FITROOM.» con visita 360°, entrenamiento y modalidades, entrevistas, libro, blog, opiniones y contacto. No quitar secciones del modelo; el dossier solo añade información. Tipografía, tamaños y colores del modelo: Inter 400/700 (fuentes en `src/static/fonts/`), titulares en negrita con interletrado -0,05em, fondo #f1efe9, texto #202725, cobre #92552e. Nada de cursivas largas. El recorrido debe funcionar también en ventanas bajas (vista previa) y los vídeos de YouTube se abren en YouTube (el reproductor incrustado falla en la vista previa). En las tarjetas del recorrido no puede quedar texto ni foto recortados: revisar a 1280×720 y 1440×900. Fotos reales en `src/static/img/fotos/` (la del estudio sale de la visita 360°). Retrato en B/N: «Fotografía: Rafa Plaza». La visita 360° va en `site.json` (`business.tour_360`) y se ve en un visor propio (WebGL, `mountPano` en site.js) con enlace a Google Maps. El blog se edita en `src/blog/articulos.json` (sin precios).

## Flujo de trabajo
- Trabaja en una rama nueva, ejecuta `python3 build.py`, haz commit de `src/` y `public/` y abre un pull request. Jose lo aprueba; al fusionarlo en `main`, GitHub Pages publica la web en 1–2 minutos.
- **Alojamiento (5/12/2026):** la web se sirve desde GitHub Pages, no desde Cloudflare. Motivo: en España, durante los partidos de LaLiga, las operadoras bloquean direcciones de Cloudflare y la web dejaba de cargar. Cloudflare solo gestiona el DNS: registros A/AAAA de GitHub Pages y `www` CNAME a `josecano160.github.io`, todos «DNS only» (nube gris). **No activar nunca la nube naranja ni volver a conectar el dominio al Worker.** El repositorio es público (requisito de Pages gratis). El contador de clics (`/c/*`, `worker.js`, `/estadisticas-clics/`) ya no funciona en el dominio.
- Revisa que no queden enlaces rotos y que cada página tenga title y description únicos.
- Las fotos van en `src/static/img/` (WebP o JPG optimizado, con `width`, `height` y `alt` descriptivo). Sustituyen a los bloques `<div class="photo-ph">`.

## SEO en la página (diciembre 2026)
- Cada página ataca una búsqueda: portada → entrenador personal Barrio de Salamanca/Madrid; /entrenamiento-personal/; /entrenador-personal-a-domicilio/; /entrenamiento-personal-online/; /nutricion/; /bioimpedancia/; /presoterapia/; /jose-cano/ (marca).
- La palabra clave va dentro del `<h1>` con `<span class="h1-kw">…</span>` encima del titular elegante.
- Títulos ≤ 60 caracteres y descripciones ≤ 155.
- Todas las fotos llevan `alt`. Las del blog salen del diccionario `ALT` de build.py.
- Enlaces internos: cabecera `related: /ruta/, /ruta/` (y `teaser:`) genera el bloque «También te puede interesar». En los artículos, `[texto](/ruta/)` dentro del texto crea un enlace, y el campo `related` añade el bloque.
- El blog se escribe en tuteo, sin cifras ni estudios sin fuente y sin promesas médicas.
