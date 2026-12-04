/* FITROOM by Jose Cano — efectos de la web (sin dependencias).
   1. Recorrido 3D de tarjetas en la portada (como el boceto Ámbar).
   2. Apariciones suaves al hacer scroll y grabados que se "dibujan".
   3. Contadores animados. */
{
  document.documentElement.classList.add("js");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ------------------------------------------------ 1. recorrido 3D */
  const journey = document.querySelector("[data-journey]");
  if (journey) {
    const planes = [...journey.querySelectorAll(".plane")];
    const n = planes.length;
    const tabs = journey.querySelector(".dock-tabs");
    const status = journey.querySelector(".journey-status");
    const bar = journey.querySelector(".dock-progress span");
    const stage = journey.querySelector(".journey-stage");
    journey.style.setProperty("--chapters", String(n + 0.6));
    const tabButtons = planes.map((p, i) => {
      const li = document.createElement("li");
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = p.dataset.title || String(i + 1);
      b.addEventListener("click", () => goTo(i));
      li.appendChild(b);
      tabs.appendChild(li);
      return b;
    });
    let isStatic = false;
    let ticking = false;
    let current = -1;

    const mq = window.matchMedia("(max-width: 760px)");
    function setMode() {
      isStatic = reduce || mq.matches;
      journey.classList.toggle("is-3d", !isStatic);
      if (isStatic) planes.forEach(p => { p.style.transform = ""; p.style.opacity = ""; p.style.zIndex = ""; });
      else update();
    }

    function progress() {
      const rect = journey.getBoundingClientRect();
      const total = journey.offsetHeight - stage.offsetHeight;
      const p = Math.min(Math.max(-rect.top / Math.max(total, 1), 0), 1);
      return p * (n - 1);
    }

    function goTo(i) {
      const total = journey.offsetHeight - stage.offsetHeight;
      const top = journey.getBoundingClientRect().top + window.scrollY;
      window.scrollTo({ top: top + (total * i) / (n - 1) + 1, behavior: reduce ? "auto" : "smooth" });
    }

    function update() {
      ticking = false;
      if (isStatic) return;
      const t = progress();
      const vw = stage.clientWidth;
      const vh = stage.clientHeight;
      planes.forEach((plane, i) => {
        const d = i - t;
        const ad = Math.abs(d);
        const w = plane.offsetWidth;
        const h = plane.offsetHeight;
        let x = d * w * 0.82;
        let z = -ad * 300;
        let ry = -d * 22;
        let s = 1;
        let radius = 10;
        if (i === 0 && t < 1) {
          // la portada empieza a pantalla completa y se encoge hasta ser una tarjeta
          const grow = Math.max(0, 1 - t / 0.55);
          const cover = Math.max(vw / w, (vh + 60) / h);
          s = 1 + (cover - 1) * easeOut(grow);
          radius = 10 * (1 - grow);
          if (grow > 0) { x = d * w * 0.82 * (1 - grow); z *= 1 - grow; ry *= 1 - grow; }
        }
        plane.style.transform = `translate3d(${x.toFixed(1)}px,0,${z.toFixed(1)}px) rotateY(${ry.toFixed(2)}deg) scale(${s.toFixed(4)})`;
        plane.style.borderRadius = radius.toFixed(1) + "px";
        plane.style.opacity = String(Math.max(0, Math.min(1, 1.6 - ad * 0.75)).toFixed(3));
        plane.style.zIndex = String(100 - Math.round(ad * 10));
        plane.style.pointerEvents = ad < 0.5 ? "auto" : "none";
        plane.setAttribute("aria-hidden", ad < 0.5 ? "false" : "true");
      });
      journey.classList.toggle("at-start", t < 0.45);
      planes[0].style.borderColor = t < 0.3 ? "transparent" : "";
      const idx = Math.round(t);
      if (idx !== current) {
        current = idx;
        tabButtons.forEach((b, i) => b.setAttribute("aria-current", i === idx ? "true" : "false"));
        status.textContent = `${String(idx + 1).padStart(2, "0")} / ${String(n).padStart(2, "0")} · ${planes[idx].dataset.title}`;
      }
      bar.style.width = ((t / (n - 1)) * 100).toFixed(2) + "%";
    }

    function easeOut(x) { return 1 - Math.pow(1 - x, 3); }
    function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }

    journey.querySelectorAll(".dock-arrow").forEach(b =>
      b.addEventListener("click", () => goTo(Math.min(n - 1, Math.max(0, Math.round(progress()) + Number(b.dataset.step))))));
    document.addEventListener("keydown", e => {
      if (isStatic || !["ArrowLeft", "ArrowRight"].includes(e.key)) return;
      const r = journey.getBoundingClientRect();
      if (r.top > 1 || r.bottom < stage.offsetHeight) return;
      e.preventDefault();
      goTo(Math.min(n - 1, Math.max(0, Math.round(progress()) + (e.key === "ArrowRight" ? 1 : -1))));
    });
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    mq.addEventListener ? mq.addEventListener("change", setMode) : mq.addListener(setMode);
    setMode();
  }


  /* ------------------------------------------------ 4. titulares que se descubren palabra a palabra */
  if (!reduce) {
    document.querySelectorAll("[data-split]").forEach(el => {
      const walk = node => {
        [...node.childNodes].forEach(ch => {
          if (ch.nodeType === 3) {
            const frag = document.createDocumentFragment();
            ch.textContent.split(/(\s+)/).forEach(part => {
              if (!part) return;
              if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
              const w = document.createElement("span"); w.className = "w";
              const i = document.createElement("span"); i.textContent = part;
              w.appendChild(i); frag.appendChild(w);
            });
            ch.replaceWith(frag);
          } else if (ch.nodeType === 1 && ch.tagName !== "BR") walk(ch);
        });
      };
      walk(el);
      el.classList.add("split-reveal");
      el.querySelectorAll(".w > span").forEach((s, k) => { s.style.transitionDelay = (k * 0.06).toFixed(2) + "s"; });
      if (!el.hasAttribute("data-reveal")) el.setAttribute("data-reveal", "");
    });
  }

  /* ------------------------------------------------ 5. resplandor dorado que sigue al ratón (zonas oscuras) */
  if (!reduce && window.matchMedia("(pointer: fine)").matches) {
    const glow = document.createElement("div");
    glow.className = "cursor-glow";
    document.body.appendChild(glow);
    let gx = 0, gy = 0, raf = 0;
    document.addEventListener("pointermove", e => {
      gx = e.clientX; gy = e.clientY;
      const dark = e.target.closest && e.target.closest(".night, .page-hero, .journey, .welcome, .creds, .site-footer, .marquee");
      glow.classList.toggle("on", !!dark);
      if (!raf) raf = requestAnimationFrame(() => { glow.style.transform = `translate3d(${gx}px,${gy}px,0)`; raf = 0; });
    }, { passive: true });
  }

  /* ------------------------------------------------ 2. apariciones */
  const revealables = document.querySelectorAll("[data-reveal]");
  if ("IntersectionObserver" in window && !reduce) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.12 });
    revealables.forEach(el => io.observe(el));
  } else {
    revealables.forEach(el => el.classList.add("in"));
  }

  /* ------------------------------------------------ 3. contadores */
  const counters = document.querySelectorAll("[data-count]");
  if (counters.length && "IntersectionObserver" in window && !reduce) {
    const co = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        co.unobserve(en.target);
        const el = en.target;
        const end = Number(el.dataset.count);
        const start = end > 1000 ? end - 40 : 0;
        const prefix = el.dataset.prefix || "";
        const t0 = performance.now();
        const dur = 1600;
        const step = now => {
          const k = Math.min(1, (now - t0) / dur);
          const v = Math.round(start + (end - start) * (1 - Math.pow(1 - k, 3)));
          el.textContent = prefix + v;
          if (k < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      });
    }, { threshold: 0.5 });
    counters.forEach(c => co.observe(c));
  }

  /* ------------------------------------------------ cabecera */
  const header = document.querySelector(".site-header");
  if (header) {
    const onHead = () => header.classList.toggle("scrolled", window.scrollY > 20);
    window.addEventListener("scroll", onHead, { passive: true });
    onHead();
  }
}
