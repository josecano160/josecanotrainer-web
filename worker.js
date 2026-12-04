// Worker de josecanotrainer.com
// - Sirve la web estática (carpeta public/).
// - Cuenta, sin cookies ni datos personales, los clics en WhatsApp, llamada, correo y mapa.
//   El navegador avisa a /c/<tipo> y aquí solo se suma 1 al contador del mes.
// - /estadisticas-clics/ enseña los totales por mes (página oculta a Google).

const TIPOS = {
  whatsapp: "WhatsApp",
  llamada: "Llamadas (pulsar el teléfono)",
  correo: "Correo",
  mapa: "Cómo llegar (Google Maps)",
  resena: "Dejar reseña en Google",
};

function mesActual() {
  return new Date().toLocaleDateString("sv-SE", { timeZone: "Europe/Madrid" }).slice(0, 7);
}

async function sumar(env, clave) {
  const actual = parseInt((await env.CLICS.get(clave)) || "0", 10);
  await env.CLICS.put(clave, String(actual + 1));
}

async function estadisticas(env) {
  const lista = await env.CLICS.list({ limit: 1000 });
  const datos = {};
  for (const k of lista.keys) {
    const [mes, tipo] = k.name.split(":");
    if (!TIPOS[tipo]) continue;
    (datos[mes] ||= {})[tipo] = parseInt((await env.CLICS.get(k.name)) || "0", 10);
  }
  const meses = Object.keys(datos).sort().reverse();
  const cab = Object.values(TIPOS).map((t) => `<th>${t}</th>`).join("");
  const filas = meses.length
    ? meses.map((m) => `<tr><td>${m}</td>${Object.keys(TIPOS).map((t) => `<td>${datos[m][t] || 0}</td>`).join("")}</tr>`).join("")
    : `<tr><td colspan="${Object.keys(TIPOS).length + 1}">Todavía no hay clics registrados.</td></tr>`;
  const html = `<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Clics de contacto · josecanotrainer.com</title>
<style>body{font-family:system-ui,sans-serif;background:#f1efe9;color:#202725;padding:32px}h1{letter-spacing:-.03em}
table{border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden}th,td{padding:10px 14px;border-bottom:1px solid #e5e1d8;text-align:left}
th{background:#92552e;color:#fff;font-weight:600}p{max-width:640px;color:#555}</style></head><body>
<h1>Clics de contacto en la web</h1>
<p>Cuántas veces alguien ha pulsado cada botón de contacto, por mes (hora de Madrid). No se guarda quién lo pulsa: solo el número.</p>
<table><thead><tr><th>Mes</th>${cab}</tr></thead><tbody>${filas}</tbody></table></body></html>`;
  return new Response(html, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const m = url.pathname.match(/^\/c\/([a-z]+)\/?$/);
    if (m) {
      if (request.method === "POST" && TIPOS[m[1]]) {
        try {
          await sumar(env, `${mesActual()}:${m[1]}`);
        } catch (e) {}
      }
      return new Response(null, { status: 204, headers: { "cache-control": "no-store" } });
    }
    if (url.pathname.replace(/\/$/, "") === "/estadisticas-clics") return estadisticas(env);
    return env.ASSETS.fetch(request);
  },
};
