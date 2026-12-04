/* FITROOM by Jose Cano — efectos de la web (sin dependencias).
   1. Recorrido de la portada (versión «Perla»): las tarjetas suben desde abajo
      y se apilan sobre la anterior, que retrocede suavemente.
   2. Ventanas de detalle: currículum, visita 360°, modalidades y reportaje.
   3. Apariciones suaves al hacer scroll y cabecera con fondo al bajar.
   4. Formulario de contacto que prepara el mensaje de WhatsApp.
   Todo respeta prefers-reduced-motion. Sin JavaScript la web se lee entera. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const clamp = (n, a = 0, b = 1) => Math.max(a, Math.min(b, n));
  const smooth = n => { n = clamp(n); return n * n * (3 - 2 * n); };
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  document.documentElement.classList.add("js");

  /* ------------------------------------------------ cabecera */
  const header = $(".site-header");
  const onScrollHeader = () => header && header.classList.toggle("scrolled", scrollY > 12);
  addEventListener("scroll", onScrollHeader, { passive: true });
  onScrollHeader();

  /* ------------------------------------------------ 1. recorrido */
  const journey = $("[data-journey]");
  if (journey) {
    const scene = $(".scene", journey);
    const planes = $$("[data-plane]", journey);
    const count = planes.length;
    const intro = 0.85;
    const duration = intro + count - 1;
    const labels = planes.map(p => p.dataset.title);
    const tabsBox = $(".chapter-tabs", journey);
    tabsBox.innerHTML = labels.map((l, i) => `<button type="button" data-chapter="${i}" aria-pressed="false">${l}</button>`).join("");
    const tabs = $$("button", tabsBox);
    const status = $(".chapter-status", journey);
    const fill = $(".journey-progress span", journey);
    const hint = $(".scroll-hint", journey);
    const prev = $('[data-step="-1"]', journey), next = $('[data-step="1"]', journey);
    const small = matchMedia("(max-height: 500px)"); // móvil en horizontal: tarjetas apiladas
    const phone = matchMedia("(max-width: 760px)");   // móvil en vertical: recorrido adaptado
    let enhanced = false, active = -1, pending = false, start = 0, distance = 1, W = 1, H = 1;

    const measure = () => {
      start = journey.getBoundingClientRect().top + scrollY;
      distance = Math.max(1, journey.offsetHeight - scene.offsetHeight);
      W = scene.clientWidth; H = scene.clientHeight;
    };
    // en el móvil la tarjeta ocupa el hueco entre la cabecera y la barra de capítulos
    const DOCK = 72;
    const headerH = () => (header ? header.offsetHeight : 70);
    const offset = () => phone.matches ? (headerH() + 6 - DOCK) / 2 : (H < 760 ? 11 : -12);
    const cardSize = fold => {
      const w = phone.matches ? W - 20 : Math.min(1180, W * (W < 1000 ? 0.92 : 0.86));
      const h = phone.matches ? H - headerH() - 6 - DOCK : Math.min(690, H - (H < 760 ? 170 : 250));
      return { w: W + (w - W) * fold, h: H + (h - H) * fold };
    };
    const setActive = n => {
      if (n === active) return;
      active = n;
      tabs.forEach((t, i) => t.setAttribute("aria-pressed", String(i === n)));
      prev.disabled = n === 0; next.disabled = n === count - 1;
      status.textContent = `${String(n + 1).padStart(2, "0")} / ${String(count).padStart(2, "0")} · ${labels[n]}`;
    };
    const paint = () => {
      pending = false;
      if (!enhanced) return;
      const fraction = clamp((scrollY - start) / distance);
      const stage = fraction * duration;
      const fold = smooth(stage / intro);
      const progress = clamp(stage - intro, 0, count - 1);
      const current = Math.min(count - 1, Math.floor(progress + 0.18));
      setActive(current);
      journey.classList.toggle("at-start", fold < 0.5);
      const size = cardSize(1);
      const off = offset();
      planes.forEach((plane, i) => {
        const d = i - progress;
        // la tarjeta actual retrocede; la siguiente sube desde abajo y se coloca encima
        const y = d > 0 ? d * (H * 0.94) : d * 24;
        const z = d < 0 ? d * 120 : 0;
        const rx = d > 0 ? Math.min(d, 1) * 4 : 0;
        const rz = d > 0 ? Math.min(d, 1) * -1.2 : 0;
        const scale = d < 0 ? Math.max(0.86, 1 + d * 0.06) : 1;
        const opacity = clamp(1 - Math.max(0, -d - 0.25) * 1.5);
        plane.style.transform = `translate(-50%, -50%) translate3d(0, ${y}px, ${z}px) rotateX(${rx}deg) rotateZ(${rz}deg) scale(${scale})`;
        plane.style.opacity = opacity;
        plane.style.visibility = Math.abs(d) < 1.4 && opacity > 0 ? "visible" : "hidden";
        plane.style.zIndex = String(10 + i);
        plane.inert = i !== current;
        if (i === 0) {
          const s = cardSize(fold);
          plane.style.width = `${s.w}px`; plane.style.height = `${s.h}px`;
          plane.style.top = `calc(50% + ${off * fold}px)`;
          // en el móvil, el texto de la portada no queda debajo de la cabecera mientras ocupa toda la pantalla
          plane.style.setProperty("--lift", phone.matches ? `${(1 - fold) * headerH()}px` : "0px");
          plane.style.borderRadius = `${(phone.matches ? 22 : 28) * fold}px`;
          plane.style.borderColor = `rgba(67,57,45,${0.16 * fold})`;
          plane.style.boxShadow = fold > 0.02 ? `0 30px 90px rgba(40,30,18,${0.22 * fold})` : "none";
        } else {
          plane.style.width = `${size.w}px`; plane.style.height = `${size.h}px`;
          plane.style.top = `calc(50% + ${off}px)`;
        }
      });
      fill.style.transform = `scaleX(${fraction})`;
      const en = document.documentElement.lang === "en";
      hint.textContent = progress > count - 1.3 ? (en ? "Keep discovering Jose ↓" : "Sigue descubriendo a Jose ↓") : (en ? "Scroll to discover ↓" : "Desliza para descubrir ↓");
    };
    const schedule = () => { if (!pending) { pending = true; requestAnimationFrame(paint); } };
    const configure = () => {
      enhanced = !reduce.matches && !small.matches;
      journey.classList.toggle("is-3d", enhanced);
      planes.forEach(p => { p.style.cssText = ""; p.inert = false; });
      active = -1;
      measure();
      if (enhanced) schedule(); else journey.classList.remove("at-start");
    };
    const goTo = i => {
      i = clamp(i, 0, count - 1);
      const behavior = reduce.matches ? "auto" : "smooth";
      if (enhanced) { measure(); scrollTo({ top: start + (i <= 0 ? 0 : (intro + i) / duration) * distance + 2, behavior }); }
      else planes[i].scrollIntoView({ block: "start", behavior });
    };
    journey.addEventListener("click", e => {
      const b = e.target.closest("[data-chapter]");
      if (b) goTo(Number(b.dataset.chapter));
      const s = e.target.closest("[data-step]");
      if (s) goTo(active + Number(s.dataset.step));
    });
    addEventListener("scroll", schedule, { passive: true });
    addEventListener("resize", () => { measure(); schedule(); }, { passive: true });
    reduce.addEventListener("change", configure);
    small.addEventListener("change", configure);
    phone.addEventListener("change", configure);
    configure();
    if (document.fonts) document.fonts.ready.then(() => { measure(); schedule(); });
    addEventListener("load", () => { measure(); schedule(); });
  }

  /* ------------------------------------------------ 2. ventanas de detalle */
  const EN = document.documentElement.lang === "en";
  const L = (es, en) => (EN ? en : es);
  const SERVICES = EN ? {
    domicilio: ["Training at home", "Train at home with the same one-to-one coaching as in the studio. Talk to Jose about your space, your schedule and where you live."],
    online: ["Online training", "Live video sessions for when you travel or prefer to train remotely. Tell Jose your goals and you’ll plan the follow-up together."],
    express: ["Express Training", "For very tight schedules. Talk to Jose about the time you have and the goal you want to work on."],
    fit: ["Fit Training", "Ask Jose what the programme involves and how it fits with your training."],
    electro: ["Electrofitness", "Training with electrical muscle stimulation (EMS). Ask Jose whether this format is right for you."],
  } : {
    domicilio: ["Entrenamiento a domicilio", "Entrena en casa con el mismo acompañamiento personal que en el estudio. Habla con Jose sobre tu espacio, tus horarios y la zona en la que vives."],
    online: ["Entrenamiento online", "Sesiones por videoconferencia para cuando viajas o prefieres entrenar a distancia. Cuéntale a Jose tus objetivos y organizaréis juntos el seguimiento."],
    express: ["Entrenamiento Express", "Para agendas muy apretadas. Habla con Jose sobre el tiempo del que dispones y el objetivo que quieres trabajar."],
    fit: ["Entrenamiento Fit", "Consulta con Jose el contenido del programa y cómo encaja con tu entrenamiento."],
    electro: ["Electrofitness", "Entrenamiento con electroestimulación (EMS). Consulta con Jose si esta modalidad es adecuada para ti."],
  };
  const WA = "https://wa.me/34666517224";
  // enlaces internos tomados del menú o del pie (así funcionan también en la vista previa)
  const link = slug => { const a = $(`a[href*="${slug}"]`); return a ? a.getAttribute("href") : `/${slug}/`; };
  const tour = document.body.dataset.tour || "";
  const panoSrc = () => { const i = $('img[src*="estudio-fitroom-panoramica"]'); return i ? i.getAttribute("src").replace("estudio-fitroom-panoramica", "fitroom-360") : "/img/fotos/fitroom-360.webp"; };

  /* visor 360° propio (WebGL): la foto esférica del estudio, sin depender de Google */
  function mountPano(box, src) {
    const canvas = $("canvas", box);
    const gl = canvas.getContext("webgl", { antialias: true });
    const img = new Image();
    let yaw = -0.63, pitch = -0.08, fov = 1.45, auto = true, raf = 0, ready = false;
    if (!gl) { box.classList.add("pano-flat"); box.innerHTML = `<div class="pano-scroll"><img src="${src}" alt="${L("Vista panorámica de FITROOM", "Panoramic view of FITROOM")}"></div>`; return; }
    const vs = "attribute vec2 p;varying vec2 v;void main(){v=p;gl_Position=vec4(p,0.,1.);}";
    const fs = "precision highp float;varying vec2 v;uniform sampler2D t;uniform float yaw,pitch,tf,asp;" +
      "void main(){vec3 d=normalize(vec3(v.x*tf*asp,v.y*tf,1.));float cp=cos(pitch),sp=sin(pitch);d=vec3(d.x,d.y*cp+d.z*sp,-d.y*sp+d.z*cp);" +
      "float cy=cos(yaw),sy=sin(yaw);d=vec3(d.x*cy+d.z*sy,d.y,-d.x*sy+d.z*cy);" +
      "float lon=atan(d.x,d.z),lat=asin(clamp(d.y,-1.,1.));vec2 uv=vec2(fract(lon/6.2831853+.5),.5-lat/3.1415927);gl_FragColor=texture2D(t,uv);}";
    const sh = (type, src) => { const o = gl.createShader(type); gl.shaderSource(o, src); gl.compileShader(o); return o; };
    const prog = gl.createProgram();
    gl.attachShader(prog, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(prog); gl.useProgram(prog);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(prog, "p"); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const u = n => gl.getUniformLocation(prog, n);
    const draw = () => {
      raf = 0;
      if (!ready || !box.isConnected) return;
      const dpr = Math.min(2, devicePixelRatio || 1), w = canvas.clientWidth, h = canvas.clientHeight;
      if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) { canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); }
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform1f(u("yaw"), yaw); gl.uniform1f(u("pitch"), pitch);
      gl.uniform1f(u("tf"), Math.tan(fov / 2) * 0.6); gl.uniform1f(u("asp"), w / h);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      if (auto && !reduce.matches) { yaw += 0.0012; req(); }
    };
    const req = () => { if (!raf) raf = requestAnimationFrame(draw); };
    img.onload = () => {
      const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      ready = true; box.classList.add("ready"); req();
    };
    img.src = src;
    let drag = null;
    canvas.addEventListener("pointerdown", e => { drag = { x: e.clientX, y: e.clientY, yaw, pitch }; auto = false; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener("pointermove", e => {
      if (!drag) return;
      const k = fov / canvas.clientHeight;
      yaw = drag.yaw - (e.clientX - drag.x) * k; pitch = Math.max(-1.3, Math.min(1.3, drag.pitch + (e.clientY - drag.y) * k)); req();
    });
    const end = () => { drag = null; };
    canvas.addEventListener("pointerup", end); canvas.addEventListener("pointercancel", end);
    canvas.addEventListener("wheel", e => { e.preventDefault(); auto = false; fov = Math.max(0.6, Math.min(1.9, fov + e.deltaY * 0.0012)); req(); }, { passive: false });
    canvas.tabIndex = 0;
    canvas.addEventListener("keydown", e => {
      const m = { ArrowLeft: [-.1, 0], ArrowRight: [.1, 0], ArrowUp: [0, .08], ArrowDown: [0, -.08] }[e.key];
      if (m) { e.preventDefault(); auto = false; yaw += m[0]; pitch = Math.max(-1.3, Math.min(1.3, pitch + m[1])); req(); }
    });
    addEventListener("resize", req);
  }

  const dialog = $("#detail-dialog");
  if (dialog) {
    const body = $("#dialog-body", dialog), title = $("#dialog-title", dialog), kicker = $("#dialog-kicker", dialog);
    let back = null;
    const esc = t => String(t).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
    const open = (t, k) => {
      if (!dialog.open) back = document.activeElement;
      title.textContent = t; kicker.textContent = k; body.replaceChildren();
      if (!dialog.open) dialog.showModal();
      dialog.scrollTop = 0;
    };
    const service = key => {
      const s = SERVICES[key]; if (!s) return;
      open(s[0], L("Modalidades de entrenamiento", "Training options"));
      body.innerHTML = `<p class="lead">${esc(s[1])}</p><div class="actions"><a class="pill warm" href="${WA}" rel="noopener">${L("Consultar con Jose ↗", "Ask Jose ↗")}</a></div><p class="modal-note">${L("Consulta el formato y la disponibilidad con Jose.", "Ask Jose about the format and availability.")}</p>`;
    };
    const detail = name => {
      if (name === "cv") {
        open(L("El currículum de Jose Cano", "Jose Cano's full record"), L("Trayectoria completa", "Career"));
        const src = $("#cv-content");
        if (src) {
          const copy = src.cloneNode(true);
          copy.removeAttribute("id");
          $$("[id]", copy).forEach(el => el.removeAttribute("id"));
          $$("[data-reveal]", copy).forEach(el => { el.removeAttribute("data-reveal"); el.classList.remove("in"); });
          const d = $("details", copy); if (d) d.open = true;
          body.append(copy);
        } else body.innerHTML = `<p><a class="pill" href="${link(L("palmares", "achievements"))}">${L("Ver el palmarés ↗", "See his achievements ↗")}</a></p>`;
      } else if (name === "tour") {
        open(L("Entra en FITROOM", "Step inside FITROOM"), L("Visita virtual / 360°", "Virtual tour / 360°"));
        body.innerHTML = `<div class="pano-viewer"><canvas aria-label="${L("Visita 360° del estudio FITROOM: arrastra para mirar alrededor", "360° tour of the FITROOM studio: drag to look around")}"></canvas><p class="pano-hint">${L("Arrastra para mirar alrededor · rueda o pellizca para acercar", "Drag to look around · scroll or pinch to zoom")}</p></div><a class="text-link" href="${esc(tour)}" target="_blank" rel="noopener">${L("Ver también en Google Maps ↗", "Also on Google Maps ↗")}</a>`;
        mountPano($(".pano-viewer", body), panoSrc());
      } else if (name === "training") {
        open(L("El entrenamiento, a tu medida", "Training, tailored to you"), L("FITROOM y otras modalidades", "FITROOM and other options"));
        body.innerHTML = `<p class="lead">${L("En FITROOM o donde te venga mejor. Hablemos de tu entrenamiento.", "At FITROOM or wherever suits you best. Let’s talk about your training.")}</p><div class="modal-services"><button type="button" data-go="${link(L("entrenamiento-personal", "personal-training"))}"><span>${L("Entrenamiento personal en FITROOM", "Personal training at FITROOM")}</span><span>↗</span></button>${Object.entries(SERVICES).map(([k, s]) => `<button type="button" data-service="${k}"><span>${esc(s[0])}</span><span>↗</span></button>`).join("")}</div>`;
      } else if (name === "video") {
        open(L("Visitamos a Jose Cano", "A visit to Jose Cano"), L("Reportaje", "Feature"));
        body.innerHTML = `<iframe class="tour-frame" title="Reportaje: visitamos a José Cano (YouTube)" src="https://www.youtube-nocookie.com/embed/p24iYBa_FBg?autoplay=1&rel=0" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe><a class="text-link" href="${link(L("prensa", "press"))}">${L("Más entrevistas y reportajes ↗", "More interviews and features ↗")}</a>`;
      }
    };
    document.addEventListener("click", e => {
      const go = e.target.closest("[data-go]");
      if (go) { location.href = go.dataset.go; return; }
      const t = e.target.closest("[data-open],[data-service]");
      if (!t) return;
      e.preventDefault();
      if (t.dataset.open) detail(t.dataset.open);
      if (t.dataset.service) service(t.dataset.service);
    });
    $(".dialog-close", dialog).addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", e => { if (e.target === dialog) dialog.close(); });
    dialog.addEventListener("close", () => { body.replaceChildren(); if (back && back.isConnected) back.focus({ preventScroll: true }); });
  }

  /* ------------------------------------------------ 3. apariciones */
  const io = ("IntersectionObserver" in window && !reduce.matches) ? new IntersectionObserver(entries => entries.forEach(en => {
    if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
  }), { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }) : null;
  const reveal = (root = document) => $$("[data-reveal]", root).forEach(el => io ? io.observe(el) : el.classList.add("in"));
  reveal();

  /* ------------------------------------------------ 4. formulario → WhatsApp */
  $$("form[data-whatsapp]").forEach(form => form.addEventListener("submit", e => {
    e.preventDefault();
    const f = new FormData(form);
    const text = EN ? `Hi Jose, I'm ${f.get("nombre")}. ${f.get("mensaje")} (Preferred option: ${f.get("modalidad")})` : `Hola Jose, soy ${f.get("nombre")}. ${f.get("mensaje")} (Modalidad: ${f.get("modalidad")})`;
    count("whatsapp");
    window.open(`https://wa.me/${form.dataset.whatsapp}?text=${encodeURIComponent(text)}`, "_blank", "noopener");
  }));

  /* ------------------------------------------------ 6. carrusel de famosos
     Avanza solo hacia la izquierda; se para con el ratón encima o al tocarlo,
     se puede arrastrar, deslizar con el dedo o mover con las flechas. */
  const initCarousel = car => {
    const vp = $(".celeb-viewport", car), track = $(".celeb-track", car);
    const SPEED = 42; // píxeles por segundo
    let paused = false, drag = null, last = 0, pos = 0;
    const half = () => track.scrollWidth / 2;
    const wrap = () => { const h = half(); if (h > 0) { if (vp.scrollLeft >= h) vp.scrollLeft -= h; else if (vp.scrollLeft <= 0) vp.scrollLeft += h; } pos = vp.scrollLeft; };
    const tick = t => {
      if (!car.isConnected) return; // el panel de servicios lo ha sustituido
      const dt = last ? Math.min(t - last, 50) : 0; last = t;
      if (!paused && !drag && !reduce.matches && document.visibilityState === "visible") { pos += SPEED * dt / 1000; vp.scrollLeft = pos; if (vp.scrollLeft >= half()) { pos -= half(); vp.scrollLeft = pos; } }
      requestAnimationFrame(tick);
    };
    vp.addEventListener("scroll", () => { if (paused || drag) wrap(); }, { passive: true });
    car.addEventListener("mouseenter", () => paused = true);
    car.addEventListener("mouseleave", () => { paused = false; pos = vp.scrollLeft; });
    vp.addEventListener("focus", () => paused = true);
    vp.addEventListener("blur", () => { paused = false; pos = vp.scrollLeft; });
    vp.addEventListener("touchstart", () => paused = true, { passive: true });
    vp.addEventListener("touchend", () => setTimeout(() => { paused = false; pos = vp.scrollLeft; }, 2500), { passive: true });
    vp.addEventListener("pointerdown", e => { if (e.pointerType !== "mouse") return; drag = { x: e.clientX, s: vp.scrollLeft }; vp.classList.add("dragging"); vp.setPointerCapture(e.pointerId); });
    vp.addEventListener("pointermove", e => { if (!drag) return; vp.scrollLeft = drag.s - (e.clientX - drag.x); wrap(); });
    const end = () => { if (!drag) return; drag = null; vp.classList.remove("dragging"); pos = vp.scrollLeft; };
    vp.addEventListener("pointerup", end); vp.addEventListener("pointercancel", end);
    const step = dir => { const w = (track.firstElementChild?.offsetWidth || 300) + 19; vp.scrollBy({ left: dir * w, behavior: "smooth" }); setTimeout(() => { wrap(); }, 500); };
    $(".prev", car)?.addEventListener("click", () => step(-1));
    $(".next", car)?.addEventListener("click", () => step(1));
    vp.addEventListener("keydown", e => { if (e.key === "ArrowRight") step(1); if (e.key === "ArrowLeft") step(-1); });
    requestAnimationFrame(() => { vp.scrollLeft = 1; pos = 1; requestAnimationFrame(tick); });
  };
  $$("[data-carousel]").forEach(initCarousel);

  /* ------------------------------------------------ 7. servicios
     Barra horizontal fija con todos los servicios. Al pulsar uno, su página se
     despliega debajo sin recargar y la barra sigue a la vista. Cada servicio
     conserva su propia dirección (Google y el botón «atrás» funcionan igual).
     Sin JavaScript, o en la vista previa local, los enlaces abren la página. */
  const tabsBar = $(".svc-tabs");
  if (tabsBar) {
    const live = /^https?:$/.test(location.protocol);
    const tabs = () => $$(".svc-tab", tabsBar);
    const headerH = () => parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--header")) || 84;
    const setActive = key => tabs().forEach(a => {
      const on = a.dataset.svc === key;
      a.classList.toggle("is-active", on);
      if (on) { a.setAttribute("aria-current", "page"); const ul = a.closest("ul"); if (ul.scrollWidth > ul.clientWidth) ul.scrollTo({ left: a.offsetLeft - 24, behavior: "smooth" }); }
      else a.removeAttribute("aria-current");
    });
    const toPanel = panel => {
      let y = 0; for (let el = panel; el; el = el.offsetParent) y += el.offsetTop; // sin contar la animación
      y -= headerH() + tabsBar.offsetHeight;
      if (Math.abs(scrollY - y) > 4) scrollTo({ top: y, behavior: reduce.matches ? "auto" : "smooth" });
    };
    const swap = (panel, key) => {
      const old = $(".svc-panel");
      panel.classList.add("svc-enter");
      old.replaceWith(panel);
      setActive(key);
      reveal(panel);
      $$("[data-carousel]", panel).forEach(initCarousel);
      toPanel(panel);
      requestAnimationFrame(() => requestAnimationFrame(() => { panel.classList.add("svc-open"); panel.classList.remove("svc-enter"); }));
    };
    const mini = (key, push) => {
      const tpl = $(`#svc-mini-${key}`); if (!tpl) return false;
      const panel = document.createElement("div");
      panel.className = "svc-panel"; panel.id = "servicio"; panel.dataset.svc = key;
      panel.append(tpl.content.cloneNode(true));
      swap(panel, key);
      if (push) history.pushState({ svc: key }, "", `${location.pathname}#${key}`);
      return true;
    };
    const load = (url, key, push) => fetch(url, { credentials: "same-origin" })
      .then(r => { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(text => {
        const doc = new DOMParser().parseFromString(text, "text/html");
        const fresh = $(".svc-panel", doc); if (!fresh) throw new Error("sin panel");
        swap(document.importNode(fresh, true), key);
        document.title = doc.title;
        const ls = $(".lang-switch", doc), cur = $(".lang-switch");
        if (ls && cur) cur.replaceWith(document.importNode(ls, true));
        if (push) history.pushState({ svc: key }, "", url);
      })
      .catch(() => { location.href = url; });
    tabsBar.addEventListener("click", e => {
      const a = e.target.closest("a.svc-tab");
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      if (a.dataset.mini) { e.preventDefault(); mini(a.dataset.svc, true); return; }
      if (!live) return;
      e.preventDefault();
      if (a.classList.contains("is-active") && !location.hash) { toPanel($(".svc-panel")); return; }
      load(a.href, a.dataset.svc, true);
    });
    addEventListener("popstate", () => {
      const k = location.hash.slice(1);
      if (k && mini(k, false)) return;
      const a = tabs().find(t => !t.dataset.mini && new URL(t.href, location.href).pathname === location.pathname);
      if (a && live) load(location.href, a.dataset.svc, false);
    });
    const k0 = location.hash.slice(1);
    if (k0 && $(`#svc-mini-${k0}`)) mini(k0, false);
  }

  /* ------------------------------------------------ 5. contador de clics de contacto
     Sin cookies ni datos personales: solo suma 1 al tipo de clic (ver worker.js). */
  function count(tipo) {
    if (!/^https?:$/.test(location.protocol) || /localhost|127\.0\.0\.1/.test(location.hostname)) return;
    try { navigator.sendBeacon(`/c/${tipo}`); } catch (e) {}
  }
  document.addEventListener("click", e => {
    const a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    const h = a.getAttribute("href");
    if (/wa\.me\/|whatsapp/i.test(h)) count("whatsapp");
    else if (/^tel:/i.test(h)) count("llamada");
    else if (/^mailto:/i.test(h)) count("correo");
    else if (/g\.page\/r\/.*review/i.test(h)) count("resena");
    else if (/google\.[a-z.]+\/maps|maps\.app\.goo|goo\.gl\/maps|maps\?cid=/i.test(h)) count("mapa");
  }, true);
})();
