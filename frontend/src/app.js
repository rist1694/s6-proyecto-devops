// El navegador solo conoce al frontend (puerto 8080). Nginx reenvía /api/ y /health
// hacia el servicio "api" usando el nombre de servicio de la red de Docker Compose.
const tabla = document.getElementById("tabla");
const filtro = document.getElementById("filtro");
const contador = document.getElementById("contador");
const estado = document.getElementById("estado");
const traza = document.getElementById("trazabilidad");

const claseEstado = { "vigente": "vigente", "en revisión": "revision", "obsoleto": "obsoleto" };

async function verificarEstado() {
  try {
    const r = await fetch("/health");
    const d = await r.json();
    estado.textContent = "API operativa (" + d.status + ")";
    estado.className = "estado estado-ok";
    traza.textContent = "respuesta recibida desde el contenedor «" + d.host +
      "» (entorno " + d.entorno + ") a las " + d.timestamp + " UTC.";
  } catch (e) {
    estado.textContent = "API sin respuesta";
    estado.className = "estado estado-error";
  }
}

async function cargarCategorias() {
  const r = await fetch("/api/categorias");
  const d = await r.json();
  d.categorias.forEach(c => {
    const o = document.createElement("option");
    o.value = c.id; o.textContent = c.nombre; filtro.appendChild(o);
  });
}

async function cargarDocumentos() {
  const url = "/api/documentos" + (filtro.value ? "?categoria=" + encodeURIComponent(filtro.value) : "");
  try {
    const r = await fetch(url);
    const d = await r.json();
    tabla.innerHTML = "";
    d.documentos.forEach(doc => {
      const tr = document.createElement("tr");
      [doc.id, doc.titulo, doc.categoria, doc.version, doc.formato, doc.actualizado].forEach(v => {
        const td = document.createElement("td"); td.textContent = v; tr.appendChild(td);
      });
      const td = document.createElement("td");
      const b = document.createElement("span");
      b.className = "badge " + (claseEstado[doc.estado] || ""); b.textContent = doc.estado;
      td.appendChild(b); tr.appendChild(td); tabla.appendChild(tr);
    });
    contador.textContent = d.total + " documento(s)";
  } catch (e) {
    tabla.innerHTML = '<tr><td colspan="7">No fue posible obtener el catálogo.</td></tr>';
  }
}

filtro.addEventListener("change", cargarDocumentos);
verificarEstado();
cargarCategorias().then(cargarDocumentos);
setInterval(verificarEstado, 15000);
