const ESTADOS_LEGIBLES = {
  completed: "Completada",
  pending: "Pendiente",
  failed: "Fallida",
  refunded: "Reembolsada",
};

const ERRORES_LEGIBLES = {
  id_faltante: "ID faltante",
  fuente_no_reconocida: "Fuente no reconocida",
  monto_invalido: "Monto inválido",
  monto_no_positivo: "Monto no positivo",
  moneda_no_soportada: "Moneda no soportada",
  estado_no_reconocido: "Estado no reconocido",
  fecha_invalida: "Fecha inválida",
};

const els = {
  kpiRow: document.getElementById("kpiRow"),
  errorBreakdown: document.getElementById("errorBreakdown"),
  tableBody: document.getElementById("tableBody"),
  emptyState: document.getElementById("emptyState"),
  rowCount: document.getElementById("rowCount"),
  filterStatus: document.getElementById("filterStatus"),
  filterCurrency: document.getElementById("filterCurrency"),
  filterSource: document.getElementById("filterSource"),
  filterValid: document.getElementById("filterValid"),
  resetFilters: document.getElementById("resetFilters"),
};

async function cargarMetricas() {
  const res = await fetch("/api/metrics");
  const data = await res.json();
  pintarKpis(data);
  pintarErrores(data.conteo_errores);
}

function pintarKpis(m) {
  const monedas = Object.entries(m.totales_por_moneda)
    .map(([moneda, total]) => `
      <div class="kpi-card">
        <p class="kpi-card__label">Total en ${moneda}</p>
        <p class="kpi-card__value">${total.toLocaleString("es-SV", { minimumFractionDigits: 2 })}</p>
      </div>`)
    .join("");

  els.kpiRow.innerHTML = `
    <div class="kpi-card">
      <p class="kpi-card__label">Total procesadas</p>
      <p class="kpi-card__value">${m.total_procesadas}</p>
    </div>
    <div class="kpi-card kpi-card--good">
      <p class="kpi-card__label">Válidas</p>
      <p class="kpi-card__value">${m.total_validas}</p>
    </div>
    <div class="kpi-card kpi-card--bad">
      <p class="kpi-card__label">Inválidas</p>
      <p class="kpi-card__value">${m.total_invalidas}</p>
    </div>
    ${monedas}
  `;
}

function pintarErrores(conteoErrores) {
  const entradas = Object.entries(conteoErrores);
  if (entradas.length === 0) {
    els.errorBreakdown.innerHTML = `<p class="error-breakdown--empty">Sin transacciones inválidas en este lote.</p>`;
    return;
  }
  els.errorBreakdown.innerHTML = entradas
    .map(([codigo, cantidad]) => `<span class="error-chip">${ERRORES_LEGIBLES[codigo] || codigo}: ${cantidad}</span>`)
    .join("");
}

function construirQuery() {
  const params = new URLSearchParams();
  if (els.filterStatus.value) params.set("status", els.filterStatus.value);
  if (els.filterCurrency.value) params.set("currency", els.filterCurrency.value);
  if (els.filterSource.value) params.set("source", els.filterSource.value);
  if (els.filterValid.value) params.set("valid", els.filterValid.value);
  return params.toString();
}

async function cargarTransacciones() {
  const query = construirQuery();
  const res = await fetch(`/api/transactions${query ? "?" + query : ""}`);
  const data = await res.json();
  pintarTabla(data);
}

function pintarTabla(transacciones) {
  els.rowCount.textContent = `${transacciones.length} transacción(es)`;

  if (transacciones.length === 0) {
    els.tableBody.innerHTML = "";
    els.emptyState.hidden = false;
    return;
  }
  els.emptyState.hidden = true;

  els.tableBody.innerHTML = transacciones
    .map((t) => {
      const estadoTexto = t.status ? (ESTADOS_LEGIBLES[t.status] || t.status) : "—";
      const estadoClase = t.status ? `stamp--${t.status}` : "stamp--none";
      const montoTexto = t.amount !== null && t.amount !== undefined
        ? t.amount.toLocaleString("es-SV", { minimumFractionDigits: 2 })
        : "—";
      const erroresTexto = t.errors.length
        ? t.errors.map((e) => ERRORES_LEGIBLES[e] || e).join(", ")
        : "—";

      return `
        <tr class="${t.valid ? "" : "is-invalid"}">
          <td class="mono">${t.id || "—"}</td>
          <td>${t.source}</td>
          <td class="mono num">${montoTexto}</td>
          <td class="mono">${t.currency || "—"}</td>
          <td><span class="stamp ${estadoClase}">${estadoTexto}</span></td>
          <td class="mono">${t.date || "—"}</td>
          <td><span class="stamp ${t.valid ? "stamp--valid" : "stamp--invalid"}">${t.valid ? "Válida" : "Inválida"}</span></td>
          <td class="${t.errors.length ? "errors-detail" : "errors-detail--none"}">${erroresTexto}</td>
        </tr>`;
    })
    .join("");
}

function llenarSelect(select, valores) {
  valores.forEach((v) => {
    const opt = document.createElement("option");
    opt.value = v;
    opt.textContent = v;
    select.appendChild(opt);
  });
}

async function inicializarFiltros() {
  const res = await fetch("/api/transactions");
  const data = await res.json();

  const estados = [...new Set(data.map((t) => t.status).filter(Boolean))].sort();
  const monedas = [...new Set(data.map((t) => t.currency).filter(Boolean))].sort();
  const fuentes = [...new Set(data.map((t) => t.source))].sort();

  llenarSelect(els.filterStatus, estados);
  llenarSelect(els.filterCurrency, monedas);
  llenarSelect(els.filterSource, fuentes);

  [els.filterStatus, els.filterCurrency, els.filterSource, els.filterValid].forEach((select) => {
    select.addEventListener("change", cargarTransacciones);
  });

  els.resetFilters.addEventListener("click", () => {
    els.filterStatus.value = "";
    els.filterCurrency.value = "";
    els.filterSource.value = "";
    els.filterValid.value = "";
    cargarTransacciones();
  });
}

async function iniciar() {
  await cargarMetricas();
  await inicializarFiltros();
  await cargarTransacciones();
}

iniciar();
