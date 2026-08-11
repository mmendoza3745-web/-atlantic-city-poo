'use strict';

const API_URL = '';
let token = localStorage.getItem('ac_token');
let esAdmin = false;

// ── Helpers HTTP ──────────────────────────────────────────────────────────────
async function apiGet(path) {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { 'Authorization': `Bearer ${token}` }
  });
  return res.json();
}

async function apiPost(path, body) {
  const res = await fetch(`${API_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
    body: JSON.stringify(body)
  });
  return res.json();
}

async function apiPut(path, body) {
  const res = await fetch(`${API_URL}${path}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
    body: JSON.stringify(body)
  });
  return res.json();
}

// ── Auth ──────────────────────────────────────────────────────────────────────
function showAlert(msg, type) {
  const box = document.getElementById('alertBox');
  if (!box) return;
  box.className = `alert alert-${type || 'danger'}`;
  box.textContent = msg;
  box.style.display = 'block';
}

async function loginEmpleado(e) {
  e.preventDefault();
  const correo = document.getElementById('correo').value;
  const contrasena = document.getElementById('pass').value;
  try {
    const res = await fetch(`${API_URL}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ correo, contrasena })
    });
    const data = await res.json();
    if (!res.ok) return showAlert(data.error || 'Error de autenticación');
    if (data.usuario.tipo_usuario === 'cliente')
      return showAlert('Acceso restringido a empleados. Usa el portal de clientes.');

    token = data.token;
    esAdmin = data.usuario.tipo_usuario === 'admin';
    localStorage.setItem('ac_token', token);

    document.getElementById('vistaAuth').style.display = 'none';
    document.getElementById('vistaEmpleado').style.display = 'block';
    document.getElementById('empNombre').textContent = data.usuario.nombre || 'Empleado';
    document.getElementById('empCargo').textContent = (data.usuario.cargo || 'STAFF').toUpperCase();
    document.getElementById('empFecha').textContent = new Date().toLocaleDateString('es-ES');

    if (esAdmin) {
      const btn = document.getElementById('btnNuevaPromo');
      if (btn) btn.style.display = 'inline-block';
    }

    // Cargar todos los datos del panel
    await Promise.all([
      loadDashboard(),
      loadReclamos(),
      loadPagos(),
      loadVisitas(),
      loadClientes(),
      loadSegmentacion(),
      loadInteracciones(),
      loadPromociones(),
      loadJuegos(),
      loadEmpleados()
    ]);
  } catch {
    showAlert('Error de conexión.');
  }
}

function logout() {
  localStorage.removeItem('ac_token');
  location.reload();
}

// ── UI ────────────────────────────────────────────────────────────────────────
const cargadoresPorTab = {
  tabDashboard: loadDashboard,
  tabReclamos: loadReclamos,
  tabPagos: loadPagos,
  tabVisitas: loadVisitas,
  tabClientes: loadClientes,
  tabSegmentacion: loadSegmentacion,
  tabInteracciones: loadInteracciones,
  tabPromociones: loadPromociones,
  tabJuegos: loadJuegos,
  tabEmpleados: loadEmpleados,
  tabTorneos: loadTorneos,
  tabEfectividad: loadEfectividad,
};

function showTab(id) {
  document.querySelectorAll('.panel-view').forEach(p => p.classList.remove('active'));
  const t = document.getElementById(id);
  if (t) t.classList.add('active');

  // Botones del sidebar (módulos operativos)
  document.querySelectorAll('.side-link').forEach(l => l.classList.remove('active'));
  document.querySelectorAll(`.side-link[onclick*="${id}"]`).forEach(l => l.classList.add('active'));

  // Botones de la barra superior "Reportes" (Dashboard, Visitas, Interacciones, Segmentación, Efectividad)
  document.querySelectorAll('#navReportes .nav-link').forEach(l => l.classList.remove('active'));
  document.querySelectorAll(`#navReportes .nav-link[onclick*="${id}"]`).forEach(l => l.classList.add('active'));

  const cargador = cargadoresPorTab[id];
  if (cargador) cargador();
}

function mostrarAlerta(msg) {
  const div = document.createElement('div');
  div.style.cssText = `position:fixed;top:20px;right:20px;z-index:9999;
    background:var(--bg-panel);border:1px solid var(--border-soft);
    border-radius:12px;padding:14px 20px;color:#fff;font-size:.88rem;
    box-shadow:0 8px 30px rgba(0,0,0,.4);max-width:350px;`;
  div.textContent = msg;
  document.body.appendChild(div);
  setTimeout(() => div.remove(), 3500);
}

// Arranque si ya hay sesión guardada
window.addEventListener('DOMContentLoaded', async () => {
  // Total clientes en el subtítulo del login
  try {
    const stats = await fetch('/api/publico/stats').then(r => r.json()).catch(() => ({}));
    const el = document.getElementById('subtotalClientes');
    if (el) el.textContent = `${stats.clientes_registrados || 0} clientes registrados`;
  } catch {/* silencioso */ }

  if (token) {
    // Verificar si el token es de empleado antes de mostrar el panel
    try {
      const perfil = await fetch('/api/auth/perfil', {
        headers: { 'Authorization': `Bearer ${token}` }
      }).then(r => r.json());
      if (perfil.perfil && ['empleado', 'admin'].includes(perfil.perfil.tipo_usuario)) {
        esAdmin = perfil.perfil.tipo_usuario === 'admin';
        document.getElementById('vistaAuth').style.display = 'none';
        document.getElementById('vistaEmpleado').style.display = 'block';
        document.getElementById('empNombre').textContent = perfil.perfil.nombre || 'Empleado';
        document.getElementById('empCargo').textContent = (perfil.perfil.cargo || 'STAFF').toUpperCase();
        document.getElementById('empFecha').textContent = new Date().toLocaleDateString('es-ES');
        if (esAdmin) {
          const btn = document.getElementById('btnNuevaPromo');
          if (btn) btn.style.display = 'inline-block';
        }
        await Promise.all([loadDashboard(), loadReclamos(), loadPagos(), loadVisitas(), loadClientes(), loadSegmentacion(), loadInteracciones(), loadPromociones(), loadJuegos(), loadEmpleados()]);
      }
    } catch {/* si falla, quedarse en login */ }
  }
});

// ── Dashboard ─────────────────────────────────────────────────────────────────
async function loadDashboard() {
  try {
    const d = await apiGet('/api/empleados/dashboard');
    document.getElementById('kpiClientes').textContent = d.total_clientes || 0;
    document.getElementById('kpiApuestas').textContent = d.apuestas_hoy || 0;
    document.getElementById('kpiReclamos').textContent = d.reclamos_pendientes || 0;
    document.getElementById('kpiRetiros').textContent = d.retiros_pendientes || 0;
    document.getElementById('kpiVolumen').textContent = `S/ ${parseFloat(d.volumen_hoy || 0).toFixed(2)}`;
    document.getElementById('kpiVisitas').textContent = d.visitas_hoy || 0;
    const empTot = document.getElementById('empTotalClientes');
    if (empTot) empTot.textContent = `${d.total_clientes || 0} clientes registrados`;
  } catch (e) { console.error(e); }
}

// ── Reclamos ──────────────────────────────────────────────────────────────────
async function loadReclamos() {
  try {
    const recs = await apiGet('/api/reclamos');
    const cont = document.getElementById('empListaReclamos');
    if (!recs.length) { cont.innerHTML = '<p class="link-muted">No hay reclamos registrados.</p>'; return; }
    cont.innerHTML = recs.map(r => `
      <div class="claim-card" id="reclamo-${r.id}">
        <div class="d-flex justify-content-between align-items-start">
          <div>
            <div style="font-weight:700;">${r.motivo}</div>
            <div class="link-muted" style="font-size:.75rem;">
              ${r.codigo} · ${r.cliente_nombre} ·
              ${new Date(r.fecha_creacion).toLocaleString('es-ES')}
              ${r.empleado_nombre ? ` · Asignado a ${r.empleado_nombre}` : ''}
            </div>
          </div>
          <span class="estado-tag estado-${r.estado}">${r.estado}</span>
        </div>
        <p class="mt-2 mb-2" style="font-size:.85rem;color:var(--text-dim);">${r.descripcion}</p>
        ${r.estado !== 'resuelto' && r.estado !== 'rechazado' ? `
          <div class="d-flex gap-2 mt-2 flex-wrap">
            <button class="btn btn-sm" style="background:var(--green);color:#000;border:none;font-weight:600;" onclick="atenderReclamo(${r.id},'resuelto')">Resolver</button>
            <button class="btn btn-sm" style="background:var(--cyan);color:#000;border:none;font-weight:600;"  onclick="atenderReclamo(${r.id},'proceso')">En proceso</button>
            <button class="btn btn-sm" style="background:var(--red);color:#fff;border:none;font-weight:600;"   onclick="atenderReclamo(${r.id},'rechazado')">Rechazar</button>
          </div>
          <div class="mt-2">
            <input type="text" class="form-control form-control-sm" id="resp-${r.id}" placeholder="Respuesta al cliente...">
          </div>` :
        `<div class="mt-2 p-2" style="background:rgba(0,229,160,.05);border-radius:8px;font-size:.8rem;">
             <strong>Respuesta:</strong> ${r.respuesta_empleado || 'Sin respuesta'}
           </div>`}
      </div>`).join('');
  } catch (e) { console.error(e); }
}

async function atenderReclamo(id, estado) {
  const inp = document.getElementById(`resp-${id}`);
  const respuesta = inp ? inp.value.trim() : '';
  const data = await apiPut(`/api/reclamos/${id}/atender`, { estado, respuesta });
  if (data.error) return mostrarAlerta('Error: ' + data.error);
  mostrarAlerta(`Reclamo ${estado}`);
  await loadReclamos();
  await loadDashboard();
}

// ── Pagos ─────────────────────────────────────────────────────────────────────
async function loadPagos() {
  try {
    const pagos = await apiGet('/api/pagos/pendientes');
    const tbody = document.getElementById('tablaPagos');
    if (!pagos.length) { tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">Sin pagos registrados</td></tr>`; return; }
    tbody.innerHTML = pagos.map(p => `
      <tr id="pago-${p.id}">
        <td>#${p.id}</td>
        <td>${p.nombre} ${p.apellido}<br><small class="link-muted">${p.correo}</small></td>
        <td>${p.tipo}</td>
        <td>${p.metodo}</td>
        <td>S/ ${parseFloat(p.monto).toFixed(2)}</td>
        <td><span class="estado-tag estado-${p.estado === 'pendiente' ? 'pendiente' : p.estado === 'completado' ? 'resuelto' : 'proceso'}">${p.estado}</span></td>
        <td>${p.estado === 'pendiente' ? `
          <button class="btn btn-sm me-1" style="background:var(--green);color:#000;border:none;font-size:.7rem;font-weight:600;" onclick="procesarPago(${p.id},'completado')">Aprobar</button>
          <button class="btn btn-sm"      style="background:var(--red);color:#fff;border:none;font-size:.7rem;font-weight:600;"   onclick="procesarPago(${p.id},'rechazado')">Rechazar</button>` : '-'}
        </td>
      </tr>`).join('');
  } catch (e) { console.error(e); }
}

async function procesarPago(id, estado) {
  const data = await apiPut(`/api/pagos/${id}/procesar`, { estado });
  if (data.error) return mostrarAlerta('Error: ' + data.error);
  mostrarAlerta(`Pago ${estado === 'completado' ? 'aprobado' : 'rechazado'}`);
  await loadPagos();
  await loadDashboard();
}

// ── Visitas ───────────────────────────────────────────────────────────────────

// Fecha local en formato YYYY-MM-DD. OJO: no usar toISOString() aquí, porque
// convierte a UTC y en zonas horarias detrás de UTC (ej. Perú, UTC-5) puede
// devolver "mañana" en vez de "hoy" durante la noche.
function _fechaLocalYMD(d = new Date()) {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

// Carga inicial: tabla con visitas de hoy + resumen (KPIs)
async function loadVisitas() {
  const hoy = _fechaLocalYMD();
  document.getElementById('visDesde').value  = hoy;
  document.getElementById('visHasta').value  = hoy;
  await Promise.all([_cargarTablaVisitas(), _cargarResumenVisitas()]);
}

// Filtra la tabla con los controles del panel inferior
async function filtrarVisitas() {
  await _cargarTablaVisitas();
}

// Botón "Hoy"
function limpiarFiltrosVisitas() {
  const hoy = _fechaLocalYMD();
  document.getElementById('visDesde').value = hoy;
  document.getElementById('visHasta').value = hoy;
  document.getElementById('visTipo').value  = '';
  _cargarTablaVisitas();
}

// Botones "7 días" / "30 días"
function setRangoVisitas(dias) {
  const hoy   = new Date();
  const desde = new Date(hoy); desde.setDate(hoy.getDate() - (dias - 1));
  document.getElementById('visDesde').value = _fechaLocalYMD(desde);
  document.getElementById('visHasta').value = _fechaLocalYMD(hoy);
  document.getElementById('visTipo').value  = '';
  _cargarTablaVisitas();
}

// ── Internos ──────────────────────────────────────────────────────────────────

async function _cargarTablaVisitas() {
  const desde = document.getElementById('visDesde').value;
  const hasta = document.getElementById('visHasta').value;
  const tipo  = document.getElementById('visTipo').value;
  const params = new URLSearchParams({ limite: 200 });
  if (desde) params.set('desde', desde);
  if (hasta) params.set('hasta', hasta);
  if (tipo)  params.set('tipo',  tipo);

  const tbody = document.getElementById('tablaVisitas');
  tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-2">Cargando...</td></tr>`;
  try {
    const v = await apiGet(`/api/empleados/visitas?${params}`);
    if (!Array.isArray(v) || !v.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">Sin visitas para ese período.</td></tr>`;
      return;
    }
    tbody.innerHTML = v.map(x => {
      const durMin = x.duracion_segundos
        ? x.duracion_segundos >= 60
          ? `${Math.floor(x.duracion_segundos/60)}m ${x.duracion_segundos%60}s`
          : `${x.duracion_segundos}s`
        : '—';
      const tipoCs = x.tipo_usuario === 'cliente' ? 'var(--cyan)'
                   : x.tipo_usuario === 'admin'   ? 'var(--red)' : 'var(--gold)';
      return `
        <tr>
          <td style="font-size:.8rem;">${new Date(x.fecha_entrada).toLocaleString('es-ES')}</td>
          <td>${x.nombre ? `${x.nombre} ${x.apellido}` : (x.correo || 'N/A')}<br>
              <small class="link-muted">${x.correo || ''}</small></td>
          <td><span style="color:${tipoCs};font-weight:600;font-size:.75rem;">${x.tipo_usuario || '-'}</span></td>
          <td style="font-size:.75rem;">${x.dispositivo || '—'} · ${x.navegador || '—'}</td>
          <td style="font-size:.75rem;">${x.ip_address || '—'}</td>
          <td style="font-size:.8rem;">${durMin}</td>
          <td style="font-size:.75rem;color:var(--text-dim);">${x.pagina_ultima || '—'}</td>
        </tr>`;
    }).join('');
  } catch (e) {
    console.error(e);
    tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">Error al cargar visitas.</td></tr>`;
  }
}

// Trae el resumen de tráfico (hoy/ayer/usuarios únicos/hora pico) para los KPIs.
// El gráfico por hora se quitó; esto solo alimenta las 4 tarjetas de arriba.
async function _cargarResumenVisitas() {
  const hoy = _fechaLocalYMD();
  const params = new URLSearchParams({ desde: hoy, hasta: hoy });

  try {
    const data = await apiGet(`/api/empleados/trafico-horas?${params}`);
    const r = data.resumen || {};
    const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val ?? '—'; };
    set('visHoy',          r.hoy           ?? '—');
    set('visAyer',         r.ayer          ?? '—');
    set('visUsuariosHoy',  r.usuarios_hoy  ?? '—');
    set('visHoraPico',     data.hora_pico  ? `${data.hora_pico.hora}:00 h (${data.hora_pico.visitas} vis.)` : '—');
  } catch (e) { console.error(e); }
}

// ── Clientes ──────────────────────────────────────────────────────────────────
async function loadClientes() {
  try {
    const c = await apiGet('/api/empleados/reporte-clientes');
    document.getElementById('tablaClientes').innerHTML = c.map(x => `
      <tr>
        <td>${x.nombre} ${x.apellido}<br><small class="link-muted">${x.correo}</small></td>
        <td><span class="badge-vip">${x.tier}</span></td>
        <td>S/ ${parseFloat(x.saldo || 0).toFixed(2)}</td>
        <td>${x.total_apuestas || 0}</td>
        <td>${x.apuestas_ganadas || 0}</td>
        <td>S/ ${parseFloat(x.total_premios || 0).toFixed(2)}</td>
        <td>${x.ultima_apuesta ? new Date(x.ultima_apuesta).toLocaleDateString('es-ES') : '-'}</td>
        <td>${x.total_reclamos || 0}</td>
        <td><button class="btn btn-sm" style="background:var(--cyan);color:#000;border:none;font-weight:600;" onclick="abrirEdicionCliente(${x.id})">Editar</button></td>
      </tr>`).join('') || `<tr><td colspan="9" class="text-center link-muted py-4">Sin datos</td></tr>`;
  } catch (e) { console.error(e); }
}

// ── Segmentación de clientes ──────────────────────────────────────────────────
function filaSegmentacion(x) {
  const colorFrec = x.segmento_frecuencia === 'Frecuente' ? 'var(--green)'
    : x.segmento_frecuencia === 'Regular' ? 'var(--gold)' : 'var(--text-dim)';
  const colorGasto = x.segmento_gasto === 'Alto gasto' ? 'var(--green)'
    : x.segmento_gasto === 'Gasto medio' ? 'var(--gold)' : 'var(--text-dim)';
  const ajusteTag = x.ajustado_manual
    ? `<span class="mov-tag" style="color:var(--purple-light);border:1px solid var(--purple-light);background:transparent;font-size:.7rem;">
         <i class="fa-solid fa-pen me-1"></i>Manual
       </span>`
    : `<span class="link-muted" style="font-size:.75rem;">Auto</span>`;

  // id_cliente puede venir como 'id' (fallback al vuelo) o 'id_cliente' (tabla)
  const idCliente = x.id_cliente || x.id;

  return `
    <tr>
      <td>${x.nombre || x.cliente_nombre} ${x.apellido || ''}<br>
        <small class="link-muted">${x.correo || ''}</small></td>
      <td><span class="badge-vip">${x.tier}</span></td>
      <td>${x.total_visitas || 0}</td>
      <td class="text-end">S/ ${parseFloat(x.gasto_acumulado || 0).toFixed(2)}</td>
      <td><span class="mov-tag" style="color:${colorFrec};background:transparent;border:1px solid ${colorFrec};">${x.segmento_frecuencia}</span></td>
      <td><span class="mov-tag" style="color:${colorGasto};background:transparent;border:1px solid ${colorGasto};">${x.segmento_gasto}</span></td>
      <td>${ajusteTag}</td>
      <td>
        <button class="btn btn-sm me-1"
          style="background:var(--cyan);color:#000;border:none;font-size:.7rem;font-weight:600;"
          onclick="verHistorialSegmento(${idCliente}, '${(x.nombre || x.cliente_nombre || '').replace(/'/g,"\\'")} ${(x.apellido || '').replace(/'/g,"\\'")}')">
          Historial
        </button>
        <button class="btn btn-sm"
          style="background:var(--purple-light);color:#000;border:none;font-size:.7rem;font-weight:600;"
          onclick="abrirAjusteSegmento(${idCliente}, '${(x.nombre || x.cliente_nombre || '').replace(/'/g,"\\'")} ${(x.apellido || '').replace(/'/g,"\\'")}', '${x.segmento_frecuencia}', '${x.segmento_gasto}')">
          Ajustar
        </button>
      </td>
    </tr>`;
}

async function loadSegmentacion() {
  try {
    const s = await apiGet('/api/empleados/segmentacion');
    const tbody = document.getElementById('tablaSegmentacion');
    if (!Array.isArray(s) || !s.length) {
      tbody.innerHTML = `<tr><td colspan="8" class="text-center link-muted py-4">Sin datos de segmentación. Pulsa "Recalcular todos" para generar.</td></tr>`;
      return;
    }
    // Mostrar fecha del cálculo más reciente si viene de la tabla
    const fechaEl = document.getElementById('segFechaCalculo');
    if (fechaEl && s[0].fecha_calculo) {
      fechaEl.textContent = `Último cálculo: ${new Date(s[0].fecha_calculo).toLocaleString('es-ES')}`;
    } else if (fechaEl) {
      fechaEl.textContent = 'Calculado en tiempo real (sin historial aún — pulsa Recalcular)';
    }
    tbody.innerHTML = s.map(filaSegmentacion).join('');
  } catch (e) { console.error(e); }
}

async function filtrarSegmentacion() {
  const frecuencia = document.getElementById('filtroFrecuenciaSeg').value;
  const gasto = document.getElementById('filtroGastoSeg').value;
  const params = new URLSearchParams();
  if (frecuencia) params.set('frecuencia', frecuencia);
  if (gasto) params.set('gasto', gasto);

  try {
    const s = await apiGet(`/api/empleados/segmentacion?${params.toString()}`);
    const tbody = document.getElementById('tablaSegmentacion');
    if (s.error) return mostrarAlerta('Error: ' + s.error);
    if (!Array.isArray(s) || !s.length) {
      tbody.innerHTML = `<tr><td colspan="8" class="text-center link-muted py-4">Sin resultados para ese filtro</td></tr>`;
      return;
    }
    tbody.innerHTML = s.map(filaSegmentacion).join('');
  } catch (e) { console.error(e); mostrarAlerta('Error al filtrar segmentación.'); }
}

// ── Interacciones (GET /api/empleados/reporte-interacciones) ────────────────
const ICONO_INTERACCION = {
  apuesta: 'fa-dice', pago: 'fa-money-bill-wave', reclamo: 'fa-triangle-exclamation', comunicacion: 'fa-envelope'
};

function filaInteraccion(x) {
  return `
    <tr>
      <td>${x.nombre} ${x.apellido}</td>
      <td><span class="badge-vip">${x.tier}</span></td>
      <td><i class="fa-solid ${ICONO_INTERACCION[x.tipo] || 'fa-circle'}"></i> ${x.tipo}</td>
      <td>${x.detalle || ''}</td>
      <td class="text-end">${x.monto != null ? `S/ ${parseFloat(x.monto).toFixed(2)}` : '-'}</td>
      <td style="font-size:.8rem;">${new Date(x.fecha).toLocaleString('es-ES')}</td>
    </tr>`;
}

async function loadInteracciones() {
  try {
    const datos = await apiGet('/api/empleados/reporte-interacciones');
    const tbody = document.getElementById('tablaInteracciones');
    if (!Array.isArray(datos) || !datos.length) {
      tbody.innerHTML = `<tr><td colspan="6" class="text-center link-muted py-4">Sin interacciones registradas</td></tr>`;
      return;
    }
    tbody.innerHTML = datos.map(filaInteraccion).join('');
  } catch (e) { console.error(e); }
}

async function filtrarInteracciones() {
  const tipo = document.getElementById('filtroTipoInt').value;
  const tier = document.getElementById('filtroTierInt').value;
  const desde = document.getElementById('filtroDesdeInt').value;
  const hasta = document.getElementById('filtroHastaInt').value;
  const params = new URLSearchParams();
  if (tipo) params.set('tipo', tipo);
  if (tier) params.set('tier', tier);
  if (desde) params.set('desde', desde);
  if (hasta) params.set('hasta', hasta);
  try {
    const datos = await apiGet(`/api/empleados/reporte-interacciones?${params.toString()}`);
    const tbody = document.getElementById('tablaInteracciones');
    if (!Array.isArray(datos) || !datos.length) {
      tbody.innerHTML = `<tr><td colspan="6" class="text-center link-muted py-4">Sin resultados para ese filtro</td></tr>`;
      return;
    }
    tbody.innerHTML = datos.map(filaInteraccion).join('');
  } catch (e) { console.error(e); }
}

function limpiarFiltrosInteracciones() {
  document.getElementById('filtroTipoInt').value = '';
  document.getElementById('filtroTierInt').value = '';
  document.getElementById('filtroDesdeInt').value = '';
  document.getElementById('filtroHastaInt').value = '';
  loadInteracciones();
}

function limpiarFiltrosSegmentacion() {
  document.getElementById('filtroFrecuenciaSeg').value = '';
  document.getElementById('filtroGastoSeg').value = '';
  loadSegmentacion();
}

// ── Búsqueda general de clientes (GET /api/clientes) ─────────────────────────
async function buscarClientes() {
  const busqueda = document.getElementById('busquedaClientes').value.trim();
  const tier = document.getElementById('filtroTierClientes').value;
  const params = new URLSearchParams();
  if (busqueda) params.set('busqueda', busqueda);
  if (tier) params.set('tier', tier);

  try {
    const clientes = await apiGet(`/api/clientes?${params.toString()}`);
    const tbody = document.getElementById('tablaClientes');
    if (!Array.isArray(clientes) || !clientes.length) {
      tbody.innerHTML = `<tr><td colspan="9" class="text-center link-muted py-4">Sin resultados para esa búsqueda</td></tr>`;
      return;
    }
    tbody.innerHTML = clientes.map(x => `
      <tr>
        <td>${x.nombre} ${x.apellido}<br><small class="link-muted">${x.correo}</small></td>
        <td><span class="badge-vip">${x.tier}</span></td>
        <td>S/ ${parseFloat(x.saldo || 0).toFixed(2)}</td>
        <td>${x.total_apuestas || 0}</td>
        <td>${x.apuestas_ganadas || 0}</td>
        <td>S/ ${parseFloat(x.total_premios || 0).toFixed(2)}</td>
        <td>${x.ultima_apuesta ? new Date(x.ultima_apuesta).toLocaleDateString('es-ES') : '-'}</td>
        <td>${x.total_reclamos || 0}</td>
        <td><button class="btn btn-sm" style="background:var(--cyan);color:#000;border:none;font-weight:600;" onclick="abrirEdicionCliente(${x.id})">Editar</button></td>
      </tr>`).join('');
  } catch (e) { console.error(e); mostrarAlerta('Error al buscar clientes.'); }
}

function limpiarBusquedaClientes() {
  document.getElementById('busquedaClientes').value = '';
  document.getElementById('filtroTierClientes').value = '';
  loadClientes();
}

async function abrirEdicionCliente(id) {
  const cliente = await apiGet(`/api/clientes/${id}`);
  if (cliente.error) return mostrarAlerta('Error: ' + cliente.error);

  document.getElementById('editarClienteId').value = id;
  document.getElementById('editarClienteNombre').textContent = `Editar: ${cliente.nombre} ${cliente.apellido}`;
  document.getElementById('editarClienteTier').value = cliente.tier || 'Bronze';
  document.getElementById('editarClienteTelefono').value = cliente.telefono || '';
  document.getElementById('editarClienteNotas').value = cliente.notas || '';

  new bootstrap.Modal(document.getElementById('modalEditarCliente')).show();
}

async function guardarEdicionCliente() {
  const id = document.getElementById('editarClienteId').value;
  const tier = document.getElementById('editarClienteTier').value;
  const telefono = document.getElementById('editarClienteTelefono').value.trim();
  const notas = document.getElementById('editarClienteNotas').value.trim();

  const data = await apiPut(`/api/clientes/${id}`, { tier, telefono, notas });
  if (data.error) return mostrarAlerta('Error: ' + data.error);

  mostrarAlerta('Cliente actualizado correctamente.');
  bootstrap.Modal.getInstance(document.getElementById('modalEditarCliente')).hide();
  await loadClientes();
}

// ── Promociones ───────────────────────────────────────────────────────────────
let promocionesCache = [];

async function loadPromociones() {
  try {
    const promos = await apiGet('/api/promociones');
    promocionesCache = promos;
    const tbody = document.getElementById('tablaPromociones');
    if (!promos.length) { tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">Sin promociones</td></tr>`; return; }
    tbody.innerHTML = promos.map(p => `
      <tr>
        <td>${p.nombre}</td>
        <td>${p.tipo}</td>
        <td><span class="badge-vip">${p.tier_objetivo}</span></td>
        <td style="font-size:.8rem;">${new Date(p.fecha_inicio).toLocaleDateString('es-ES')} – ${new Date(p.fecha_fin).toLocaleDateString('es-ES')}</td>
        <td><span class="estado-tag estado-${p.estado === 'activa' ? 'resuelto' : 'pendiente'}">${p.estado}</span></td>
        <td>${p.activas_actual || 0}</td>
        <td>${esAdmin ? `
          <button class="btn btn-sm" style="background:var(--cyan);color:#000;border:none;font-weight:600;" onclick="abrirEdicionPromocion(${p.id})">Editar</button>
          <button class="btn btn-sm" style="background:var(--red);color:#fff;border:none;font-weight:600;" onclick="eliminarPromocion(${p.id})">Eliminar</button>
        ` : '-'}</td>
      </tr>`).join('');

    const sel = document.getElementById('asignarIdPromocion');
    if (sel) {
      sel.innerHTML = promos
        .filter(p => p.estado === 'activa')
        .map(p => `<option value="${p.id}">${p.nombre}</option>`)
        .join('');
    }

    const selComu = document.getElementById('comuPromocion');
    if (selComu) {
      selComu.innerHTML = '<option value="">Ninguna</option>' + promos
        .filter(p => p.estado === 'activa')
        .map(p => `<option value="${p.id}">${p.nombre}</option>`)
        .join('');
    }
  } catch (e) { console.error(e); }
}

function mostrarFormPromocion() {
  const f = document.getElementById('formPromocion');
  if (f) f.style.display = f.style.display === 'none' ? 'block' : 'none';
}

async function crearPromocion() {
  const body = {
    nombre: document.getElementById('promoNombre').value,
    tipo: document.getElementById('promoTipo').value,
    valor: parseFloat(document.getElementById('promoValor').value),
    min_apuesta: parseFloat(document.getElementById('promoMinApuesta').value) || 0,
    max_beneficio: parseFloat(document.getElementById('promoMaxBeneficio').value) || null,
    fecha_inicio: document.getElementById('promoFechaInicio').value,
    fecha_fin: document.getElementById('promoFechaFin').value,
    usos_maximos: parseInt(document.getElementById('promoUsosMax').value) || 1,
    tier_objetivo: document.getElementById('promoTier').value,
    descripcion: document.getElementById('promoDescripcion').value
  };
  const data = await apiPost('/api/promociones', body);
  if (data.error) return mostrarAlerta('Error: ' + data.error);
  mostrarAlerta('Promoción creada.');
  document.getElementById('formPromocion').style.display = 'none';
  await loadPromociones();
}

async function asignarPromocion() {
  const correo = document.getElementById('asignarCorreoCliente').value.trim();
  const idPromo = document.getElementById('asignarIdPromocion').value;
  if (!correo || !idPromo) return mostrarAlerta('Completa correo y promoción');
  const data = await apiPost('/api/promociones/asignar', { correo_cliente: correo, id_promocion: parseInt(idPromo) });
  if (data.error) return mostrarAlerta('Error: ' + data.error);
  mostrarAlerta('Promoción asignada.');
  document.getElementById('asignarCorreoCliente').value = '';
}

// ── Editar / eliminar promoción (PUT y DELETE /api/promociones/:id) ─────────
function fechaParaInput(fechaSql) {
  // 'YYYY-MM-DD HH:MM:SS' (o ISO) -> 'YYYY-MM-DDTHH:MM' para <input type="datetime-local">
  if (!fechaSql) return '';
  return new Date(fechaSql).toISOString().slice(0, 16);
}

function abrirEdicionPromocion(id) {
  const promo = promocionesCache.find(p => p.id === id);
  if (!promo) return mostrarAlerta('No se encontró la promoción.');

  document.getElementById('editarPromoId').value = promo.id;
  document.getElementById('editarPromoNombre').value = promo.nombre;
  document.getElementById('editarPromoDescripcion').value = promo.descripcion || '';
  document.getElementById('editarPromoTipo').value = promo.tipo;
  document.getElementById('editarPromoValor').value = promo.valor;
  document.getElementById('editarPromoMinApuesta').value = promo.min_apuesta;
  document.getElementById('editarPromoMaxBeneficio').value = promo.max_beneficio;
  document.getElementById('editarPromoFechaInicio').value = fechaParaInput(promo.fecha_inicio);
  document.getElementById('editarPromoFechaFin').value = fechaParaInput(promo.fecha_fin);
  document.getElementById('editarPromoUsosMax').value = promo.usos_maximos;
  document.getElementById('editarPromoTier').value = promo.tier_objetivo;
  document.getElementById('editarPromoEstado').value = promo.estado;

  new bootstrap.Modal(document.getElementById('modalEditarPromocion')).show();
}

async function guardarEdicionPromocion() {
  const id = document.getElementById('editarPromoId').value;
  const body = {
    nombre: document.getElementById('editarPromoNombre').value,
    descripcion: document.getElementById('editarPromoDescripcion').value,
    tipo: document.getElementById('editarPromoTipo').value,
    valor: parseFloat(document.getElementById('editarPromoValor').value),
    min_apuesta: parseFloat(document.getElementById('editarPromoMinApuesta').value) || 0,
    max_beneficio: parseFloat(document.getElementById('editarPromoMaxBeneficio').value) || null,
    fecha_inicio: document.getElementById('editarPromoFechaInicio').value,
    fecha_fin: document.getElementById('editarPromoFechaFin').value,
    usos_maximos: parseInt(document.getElementById('editarPromoUsosMax').value) || 1,
    tier_objetivo: document.getElementById('editarPromoTier').value,
    estado: document.getElementById('editarPromoEstado').value,
  };
  const data = await apiPut(`/api/promociones/${id}`, body);
  if (data.detail || data.error) return mostrarAlerta('Error: ' + (data.detail || data.error));
  mostrarAlerta('Promoción actualizada.');
  bootstrap.Modal.getInstance(document.getElementById('modalEditarPromocion')).hide();
  await loadPromociones();
}

async function eliminarPromocion(id) {
  if (!confirm('¿Eliminar esta promoción? Esta acción no se puede deshacer.')) return;
  try {
    const res = await fetch(`/api/promociones/${id}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    const data = await res.json();
    if (!res.ok) return mostrarAlerta('Error: ' + (data.detail || data.error || 'No se pudo eliminar.'));
    mostrarAlerta('Promoción eliminada.');
    await loadPromociones();
  } catch (e) {
    mostrarAlerta('Error de conexión al eliminar.');
  }
}

// ── Juegos ────────────────────────────────────────────────────────────────────
async function loadJuegos() {
  try {
    const juegos = await apiGet('/api/juegos');
    const tbody = document.getElementById('tablaJuegos');
    if (!tbody) return;
    if (!juegos.length) { tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">Sin juegos</td></tr>`; return; }
    tbody.innerHTML = juegos.map(j => `
      <tr>
        <td>${j.nombre}</td>
        <td><span class="badge-vip">${j.categoria}</span></td>
        <td>S/ ${parseFloat(j.min_apuesta || 0).toFixed(2)}</td>
        <td>S/ ${parseFloat(j.max_apuesta || 0).toFixed(2)}</td>
        <td>${parseFloat(j.win_rate || 0).toFixed(2)}%</td>
        <td>${j.volatilidad}</td>
        <td><span class="estado-tag estado-${j.estado === 'activo' ? 'resuelto' : 'pendiente'}">${j.estado}</span></td>
      </tr>`).join('');
  } catch (e) { console.error(e); }
}

function mostrarFormJuego() {
  const f = document.getElementById('formJuego');
  if (f) f.style.display = f.style.display === 'none' ? 'block' : 'none';
}

async function crearJuego() {
  const body = {
    nombre: document.getElementById('juegoNombre').value.trim(),
    categoria: document.getElementById('juegoCategoria').value,
    descripcion: document.getElementById('juegoDescripcion').value.trim(),
    min_apuesta: parseFloat(document.getElementById('juegoMinApuesta').value) || 0,
    max_apuesta: parseFloat(document.getElementById('juegoMaxApuesta').value) || 0,
    win_rate: parseFloat(document.getElementById('juegoWinRate').value) || 0,
    volatilidad: document.getElementById('juegoVolatilidad').value
  };
  if (!body.nombre) return mostrarAlerta('El nombre es obligatorio.');
  const data = await apiPost('/api/juegos', body);
  if (data.error) return mostrarAlerta('Error: ' + data.error);
  mostrarAlerta('Juego creado correctamente.');
  document.getElementById('formJuego').style.display = 'none';
  document.getElementById('juegoNombre').value = '';
  document.getElementById('juegoDescripcion').value = '';
  await loadJuegos();
}

// ── Empleados ─────────────────────────────────────────────────────────────────
async function loadEmpleados() {
  try {
    const emps = await apiGet('/api/empleados');
    const tbody = document.getElementById('tablaEmpleados');
    if (!emps.length) { tbody.innerHTML = `<tr><td colspan="6" class="text-center link-muted py-4">Sin empleados</td></tr>`; return; }
    tbody.innerHTML = emps.map(e => `
      <tr>
        <td>${e.nombre} ${e.apellido}</td>
        <td><small>${e.correo}</small></td>
        <td>${e.cargo}</td>
        <td>${e.departamento || '-'}</td>
        <td><span class="estado-tag estado-${e.activo ? 'resuelto' : 'rechazado'}">${e.activo ? 'Activo' : 'Inactivo'}</span></td>
        <td>${esAdmin ? `
          <button class="btn btn-sm me-1" style="background:var(--cyan);color:#000;border:none;font-size:.7rem;font-weight:600;"
                  onclick="abrirEdicionRolEmpleado(${e.id})">
            Rol
          </button>
          <button class="btn btn-sm" style="background:var(--purple);color:#fff;border:none;font-size:.7rem;font-weight:600;"
                  onclick="toggleEmpleado(${e.id},${e.activo ? 0 : 1})">
            ${e.activo ? 'Desactivar' : 'Activar'}
          </button>` : '-'}
        </td>
      </tr>`).join('');
  } catch (e) { console.error(e); }
}

async function toggleEmpleado(id, nuevoEstado) {
  const data = await apiPut(`/api/empleados/${id}/estado`, { activo: nuevoEstado });
  if (data.error) return mostrarAlerta('Error: ' + data.error);
  mostrarAlerta(`Empleado ${nuevoEstado ? 'activado' : 'desactivado'}.`);
  await loadEmpleados();
}

// ── Editar rol y permisos (PUT /api/empleados/:id/rol) ──────────────────────
const PERMISOS_KEYS = ['clientes', 'pagos', 'reclamos', 'promociones', 'juegos', 'empleados', 'reportes', 'comunicaciones'];

async function abrirEdicionRolEmpleado(id) {
  const emp = await apiGet(`/api/empleados/${id}`);
  if (emp.error) return mostrarAlerta('Error: ' + emp.error);

  document.getElementById('editarRolId').value = id;
  document.getElementById('editarRolNombre').textContent = `Editar rol: ${emp.nombre} ${emp.apellido}`;
  document.getElementById('editarRolCargo').value = emp.cargo || '';
  document.getElementById('editarRolDepartamento').value = emp.departamento || '';
  document.getElementById('editarRolTipoUsuario').value = emp.tipo_usuario === 'admin' ? 'admin' : 'empleado';

  let permisos = {};
  try {
    permisos = typeof emp.permisos === 'string' ? JSON.parse(emp.permisos) : (emp.permisos || {});
  } catch { permisos = {}; }

  PERMISOS_KEYS.forEach(key => {
    const checkbox = document.getElementById(`perm${key.charAt(0).toUpperCase()}${key.slice(1)}`);
    if (checkbox) checkbox.checked = !!permisos[key];
  });

  new bootstrap.Modal(document.getElementById('modalEditarRol')).show();
}

async function guardarRolEmpleado() {
  const id = document.getElementById('editarRolId').value;
  const cargo = document.getElementById('editarRolCargo').value.trim();
  const departamento = document.getElementById('editarRolDepartamento').value.trim();
  const tipo_usuario = document.getElementById('editarRolTipoUsuario').value;

  if (!cargo) return mostrarAlerta('El cargo es obligatorio.');

  const permisos = {};
  PERMISOS_KEYS.forEach(key => {
    const checkbox = document.getElementById(`perm${key.charAt(0).toUpperCase()}${key.slice(1)}`);
    permisos[key] = !!(checkbox && checkbox.checked);
  });

  const body = { cargo, departamento: departamento || null, permisos, tipo_usuario };

  const data = await apiPut(`/api/empleados/${id}/rol`, body);
  if (data.error) return mostrarAlerta('Error: ' + data.error);

  mostrarAlerta('Rol y permisos actualizados correctamente.');
  bootstrap.Modal.getInstance(document.getElementById('modalEditarRol')).hide();
  await loadEmpleados();
}

// ── Comunicaciones (POST /, GET /cliente/:correo) ────────────────────────────
async function enviarComunicacion() {
  const correo_cliente = document.getElementById('comuCorreoCliente').value.trim();
  const tipo = document.getElementById('comuTipo').value;
  const canal = document.getElementById('comuCanal').value;
  const idPromo = document.getElementById('comuPromocion').value;
  const asunto = document.getElementById('comuAsunto').value.trim();
  const mensaje = document.getElementById('comuMensaje').value.trim();

  if (!correo_cliente) return mostrarAlerta('Indica el correo del cliente.');
  if (!asunto || !mensaje) return mostrarAlerta('Asunto y mensaje son obligatorios.');

  const data = await apiPost('/api/comunicaciones', {
    correo_cliente, tipo, canal, asunto, mensaje,
    id_promocion_relacionada: idPromo ? parseInt(idPromo) : null
  });
  if (data.error) return mostrarAlerta('Error: ' + data.error);

  mostrarAlerta('Comunicación enviada correctamente.');
  document.getElementById('comuAsunto').value = '';
  document.getElementById('comuMensaje').value = '';

  const correoBuscado = document.getElementById('comuBuscarCorreoCliente').value.trim();
  if (correoBuscado === correo_cliente) await cargarHistorialComunicaciones();
}

async function cargarHistorialComunicaciones() {
  const correo = document.getElementById('comuBuscarCorreoCliente').value.trim();
  const cont = document.getElementById('listaComunicacionesCliente');
  if (!correo) return mostrarAlerta('Ingresa el correo del cliente.');

  cont.innerHTML = '<p class="link-muted">Cargando...</p>';
  const rows = await apiGet(`/api/comunicaciones/cliente/${encodeURIComponent(correo)}`);
  if (rows.error) { cont.innerHTML = `<p class="link-muted">${rows.error}</p>`; return; }
  if (!Array.isArray(rows) || !rows.length) {
    cont.innerHTML = '<p class="link-muted">Este cliente no tiene comunicaciones registradas.</p>';
    return;
  }
  cont.innerHTML = rows.map(c => `
    <div class="claim-card">
      <div class="d-flex justify-content-between align-items-start">
        <div>
          <div style="font-weight:700;">${c.asunto}</div>
          <div class="link-muted" style="font-size:.75rem;">
            ${c.tipo} · ${c.canal} · ${new Date(c.fecha_envio).toLocaleString('es-ES')}
            ${c.promocion_nombre ? ` · Promo: ${c.promocion_nombre}` : ''}
          </div>
        </div>
        <span class="estado-tag estado-${c.estado === 'leida' ? 'resuelto' : c.estado === 'fallida' ? 'rechazado' : 'pendiente'}">${c.estado}</span>
      </div>
      <p class="mt-2 mb-0" style="font-size:.85rem;color:var(--text-dim);">${c.mensaje}</p>
    </div>`).join('');
}


// ── Torneos ───────────────────────────────────────────────────────────────────

// Pesos del podio (igual que en models/torneo.py) — para mostrar premio estimado
const PESOS_PODIO = [0.30, 0.20, 0.15, 0.10, 0.08, 0.05, 0.04, 0.03, 0.03, 0.02];

let torneoActivoId   = null;   // id del torneo cuyos standings se muestran
let torneoActivoPozo = 0;      // max_beneficio del torneo activo
let torneoActivoEstado = null; // 'activa' | 'expirada' | ...

async function loadTorneos() {
  try {
    const torneos = await apiGet('/api/torneos/');
    const tbody = document.getElementById('tablaTorneos');
    if (!tbody) return;
    if (!Array.isArray(torneos) || !torneos.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">No hay torneos registrados.</td></tr>`;
      return;
    }
    tbody.innerHTML = torneos.map(t => {
      const pozo     = parseFloat(t.max_beneficio || 0);
      const desde    = new Date(t.fecha_inicio).toLocaleDateString('es-ES');
      const hasta    = new Date(t.fecha_fin).toLocaleDateString('es-ES');
      const estadoCs = t.estado === 'activa' ? 'resuelto' : t.estado === 'expirada' ? 'rechazado' : 'pendiente';
      const yaExpiro = new Date(t.fecha_fin) < new Date();
      const puedeVerStandings = true;

      return `
        <tr>
          <td><strong>${t.nombre}</strong><br><small class="link-muted">${t.descripcion || ''}</small></td>
          <td class="text-end" style="color:var(--gold);font-weight:700;">S/ ${pozo.toFixed(2)}</td>
          <td style="font-size:.8rem;">${desde} – ${hasta}</td>
          <td><span class="estado-tag estado-${estadoCs}">${t.estado}</span></td>
          <td class="text-center">${t.participantes || 0}</td>
          <td class="text-end">S/ ${parseFloat(t.monto_total_torneo || 0).toFixed(2)}</td>
          <td>
            <button class="btn btn-sm me-1"
              style="background:var(--cyan);color:#000;border:none;font-weight:600;"
              onclick="verStandings(${t.id}, ${JSON.stringify(t.nombre)}, ${pozo}, ${JSON.stringify(t.estado)})">
              <i class="fa-solid fa-list-ol me-1"></i>Standings
            </button>
          </td>
        </tr>`;
    }).join('');
  } catch (e) {
    console.error(e);
    mostrarAlerta('Error al cargar torneos.');
  }
}

async function verStandings(idTorneo, nombre, pozo, estado) {
  torneoActivoId     = idTorneo;
  torneoActivoPozo   = pozo;
  torneoActivoEstado = estado;

  document.getElementById('torneoNombreStandings').textContent = nombre;
  document.getElementById('seccionStandings').style.display = 'block';
  document.getElementById('resultadoCierre').style.display  = 'none';

  // Botón de cierre solo si la promo está activa (no ya expirada)
  const btnCerrar = document.getElementById('btnCerrarTorneo');
  if (btnCerrar) btnCerrar.style.display = estado === 'activa' ? 'inline-block' : 'none';

  await refrescarStandings();

  // Hacer scroll suave a la sección
  document.getElementById('seccionStandings').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

async function refrescarStandings() {
  if (!torneoActivoId) return;
  const tbody = document.getElementById('tablaStandings');
  tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-2">Cargando...</td></tr>`;

  try {
    const data = await apiGet(`/api/torneos/${torneoActivoId}/standings`);
    if (data.detail || data.error) {
      tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">${data.detail || data.error}</td></tr>`;
      return;
    }

    const standings = data.standings || [];
    if (!standings.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">Ningún cliente ha apostado en este torneo todavía.</td></tr>`;
      return;
    }

    tbody.innerHTML = standings.map((s, idx) => {
      const pos       = s.posicion || (idx + 1);
      const pct       = PESOS_PODIO[idx] ?? null;
      const premioEst = pct != null ? (torneoActivoPozo * pct).toFixed(2) : '-';
      const medalIcon = pos === 1 ? '🥇' : pos === 2 ? '🥈' : pos === 3 ? '🥉' : `#${pos}`;
      const rowStyle  = pos <= 3 ? 'background:rgba(255,215,0,.04);' : '';

      return `
        <tr style="${rowStyle}">
          <td class="text-center" style="font-size:1.1rem;font-weight:800;">${medalIcon}</td>
          <td>${s.cliente_nombre}</td>
          <td><span class="badge-vip">${s.tier}</span></td>
          <td class="text-end" style="font-weight:700;">S/ ${parseFloat(s.monto_total_apostado).toFixed(2)}</td>
          <td class="text-center">${s.apuestas_count}</td>
          <td style="font-size:.8rem;">${s.fecha_ultima_apuesta ? new Date(s.fecha_ultima_apuesta).toLocaleString('es-ES') : '-'}</td>
          <td class="text-end" style="color:var(--gold);font-weight:700;">${pct != null ? `S/ ${premioEst} (${(pct * 100).toFixed(0)}%)` : '-'}</td>
        </tr>`;
    }).join('');
  } catch (e) {
    console.error(e);
    tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">Error al cargar standings.</td></tr>`;
  }
}

function cerrarPanelStandings() {
  document.getElementById('seccionStandings').style.display = 'none';
  torneoActivoId     = null;
  torneoActivoPozo   = 0;
  torneoActivoEstado = null;
}

async function confirmarCierreTorneo() {
  const nombre = document.getElementById('torneoNombreStandings').textContent;
  const pozo   = torneoActivoPozo.toLocaleString('es-PE', { minimumFractionDigits: 2 });

  if (!confirm(
    `¿Cerrar el torneo "${nombre}"?\n\n` +
    `Se repartirá S/ ${pozo} entre el top-10 actual.\n` +
    `Esta acción es IRREVERSIBLE.`
  )) return;

  const btnCerrar = document.getElementById('btnCerrarTorneo');
  if (btnCerrar) { btnCerrar.disabled = true; btnCerrar.textContent = 'Cerrando...'; }

  try {
    const res = await fetch(`/api/torneos/${torneoActivoId}/cerrar`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    const data = await res.json();

    if (!res.ok) {
      mostrarAlerta('Error: ' + (data.detail || data.error || 'No se pudo cerrar el torneo.'));
      if (btnCerrar) { btnCerrar.disabled = false; btnCerrar.textContent = 'Cerrar torneo y repartir pozo'; }
      return;
    }

    // Ocultar botón de cierre (ya no tiene sentido)
    if (btnCerrar) btnCerrar.style.display = 'none';
    torneoActivoEstado = 'expirada';

    // Mostrar resultado
    const ganadores = data.ganadores || [];
    const div = document.getElementById('resultadoCierre');
    div.style.display = 'block';
    div.innerHTML = `
      <div style="background:rgba(0,229,160,.06);border:1px solid rgba(0,229,160,.2);border-radius:12px;padding:16px;">
        <div class="eyebrow mb-3" style="color:var(--green);">
          <i class="fa-solid fa-flag-checkered me-2"></i>Torneo cerrado · Premios acreditados
        </div>
        <div class="table-responsive">
          <table class="table table-borderless mb-0" style="font-size:.87rem;">
            <thead><tr>
              <th>#</th><th>Cliente</th>
              <th class="text-end">Apostado</th>
              <th class="text-end" style="color:var(--gold);">Premio</th>
            </tr></thead>
            <tbody>
              ${ganadores.map(g => `
                <tr>
                  <td style="font-weight:800;">${g.posicion === 1 ? '🥇' : g.posicion === 2 ? '🥈' : g.posicion === 3 ? '🥉' : '#' + g.posicion}</td>
                  <td>${g.nombre}</td>
                  <td class="text-end">S/ ${parseFloat(g.monto_apostado || g.monto_total_apostado || 0).toFixed(2)}</td>
                  <td class="text-end" style="color:var(--gold);font-weight:700;">S/ ${parseFloat(g.premio).toFixed(2)}</td>
                </tr>`).join('')}
            </tbody>
          </table>
        </div>
      </div>`;

    // Refrescar tabla de torneos para que muestre estado 'expirada'
    await loadTorneos();
    mostrarAlerta('Torneo cerrado y premios acreditados correctamente.');
  } catch (e) {
    console.error(e);
    mostrarAlerta('Error de conexión al cerrar el torneo.');
    if (btnCerrar) { btnCerrar.disabled = false; btnCerrar.textContent = 'Cerrar torneo y repartir pozo'; }
  }
}


// ── Efectividad de promociones ────────────────────────────────────────────────

async function loadEfectividad() {
  await Promise.all([
    cargarKpisEfectividad(),
    cargarTablaEfectividad(),
  ]);
}

async function cargarKpisEfectividad() {
  try {
    const r = await apiGet('/api/promociones/efectividad/resumen');
    const set = (id, val, sufijo = '') => {
      const el = document.getElementById(id);
      if (el) el.textContent = val != null ? `${val}${sufijo}` : '—';
    };
    set('kpiAvgUso',          r.avg_tasa_uso,        '%');
    set('kpiTotalSugeridas',  r.total_sugeridas,     '');
    set('kpiTotalConvertidas',r.total_convertidas,   '');
    set('kpiAvgConversion',   r.avg_tasa_conversion, '%');
  } catch (e) { console.error(e); }
}

async function cargarTablaEfectividad() {
  const tbody = document.getElementById('tablaEfectividad');
  if (!tbody) return;
  try {
    const rows = await apiGet('/api/promociones/efectividad');
    if (!Array.isArray(rows) || !rows.length) {
      tbody.innerHTML = `<tr><td colspan="12" class="text-center link-muted py-4">Sin datos de efectividad.</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(p => {
      const estadoCs  = p.estado === 'activa' ? 'resuelto' : p.estado === 'expirada' ? 'rechazado' : 'pendiente';
      const tasaUso   = p.tasa_uso_pct != null ? `${p.tasa_uso_pct}%` : '—';
      const tasaConv  = p.tasa_conversion_pct != null ? `${p.tasa_conversion_pct}%` : '—';

      // Color semáforo para tasa de uso
      const colorUso = p.tasa_uso_pct >= 60 ? 'var(--green)'
                     : p.tasa_uso_pct >= 30 ? 'var(--gold)'
                     : 'var(--red)';
      const colorConv = p.tasa_conversion_pct >= 40 ? 'var(--green)'
                      : p.tasa_conversion_pct >= 15 ? 'var(--gold)'
                      : p.tasa_conversion_pct != null ? 'var(--red)' : 'var(--text-dim)';

      return `
        <tr>
          <td><strong>${p.nombre}</strong></td>
          <td><span class="badge-vip" style="font-size:.7rem;">${p.tipo}</span></td>
          <td><span class="badge-vip">${p.tier_objetivo}</span></td>
          <td><span class="estado-tag estado-${estadoCs}">${p.estado}</span></td>
          <td class="text-center">${p.total_asignaciones}</td>
          <td class="text-center">${p.total_usos}</td>
          <td class="text-center" style="color:${colorUso};font-weight:700;">${tasaUso}</td>
          <td class="text-center">${p.total_sugeridas}</td>
          <td class="text-center" style="color:${colorConv};font-weight:700;">${tasaConv}</td>
          <td class="text-end">S/ ${parseFloat(p.costo_estimado || 0).toFixed(2)}</td>
          <td class="text-end">S/ ${parseFloat(p.apuestas_generadas || 0).toFixed(2)}</td>
          <td>
            ${p.total_sugeridas > 0 ? `
              <button class="btn btn-sm"
                style="background:var(--cyan);color:#000;border:none;font-weight:600;white-space:nowrap;"
                onclick="verLogSugerencias(${p.id}, ${JSON.stringify(p.nombre)})">
                <i class="fa-solid fa-list me-1"></i>Log
              </button>` : '<span class="link-muted" style="font-size:.75rem;">Sin log</span>'}
          </td>
        </tr>`;
    }).join('');
  } catch (e) {
    console.error(e);
    tbody.innerHTML = `<tr><td colspan="12" class="text-center link-muted py-4">Error al cargar efectividad.</td></tr>`;
  }
}

async function verLogSugerencias(idPromo, nombre) {
  document.getElementById('efPromoNombre').textContent = nombre;
  document.getElementById('seccionLogSugerencias').style.display = 'block';
  document.getElementById('seccionLogSugerencias').scrollIntoView({ behavior: 'smooth', block: 'start' });

  const tbody = document.getElementById('tablaLogSugerencias');
  tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-2">Cargando...</td></tr>`;

  try {
    const rows = await apiGet(`/api/promociones/efectividad/${idPromo}/sugerencias?limite=100`);
    if (!Array.isArray(rows) || !rows.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">Sin sugerencias registradas para esta promoción.</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(s => {
      const usoReal = s.usos_realizados > 0 && s.fecha_uso_ultimo
        && new Date(s.fecha_uso_ultimo) >= new Date(s.fecha_sugerida);
      const iconUso = usoReal
        ? `<span style="color:var(--green);font-weight:700;"><i class="fa-solid fa-circle-check me-1"></i>Sí</span>`
        : `<span style="color:var(--text-dim);"><i class="fa-solid fa-circle-xmark me-1"></i>No</span>`;

      return `
        <tr>
          <td style="font-size:.8rem;">${new Date(s.fecha_sugerida).toLocaleString('es-ES')}</td>
          <td>${s.cliente_nombre}</td>
          <td><span class="badge-vip">${s.tier}</span></td>
          <td class="text-center">${s.puntaje}</td>
          <td style="font-size:.8rem;color:var(--text-dim);">${s.motivo || '—'}</td>
          <td class="text-center">${iconUso}</td>
          <td style="font-size:.8rem;">${s.fecha_uso_ultimo ? new Date(s.fecha_uso_ultimo).toLocaleString('es-ES') : '—'}</td>
        </tr>`;
    }).join('');
  } catch (e) {
    console.error(e);
    tbody.innerHTML = `<tr><td colspan="7" class="text-center link-muted py-4">Error al cargar el log.</td></tr>`;
  }
}

function cerrarLogSugerencias() {
  document.getElementById('seccionLogSugerencias').style.display = 'none';
}


// ── Segmentación: recálculo, historial y ajuste manual ────────────────────────

async function recalcularSegmentacion() {
  const btn = document.getElementById('btnRecalcularSeg');
  if (btn) { btn.disabled = true; btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-1"></i>Calculando...'; }

  try {
    const res = await fetch('/api/empleados/recalcular-segmentacion', {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    const data = await res.json();
    if (!res.ok) return mostrarAlerta('Error: ' + (data.detail || data.error));
    mostrarAlerta(data.mensaje || 'Segmentación recalculada.');
    await loadSegmentacion();
  } catch (e) {
    console.error(e);
    mostrarAlerta('Error de conexión al recalcular.');
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = '<i class="fa-solid fa-rotate me-1"></i>Recalcular todos'; }
  }
}

async function verHistorialSegmento(idCliente, nombre) {
  document.getElementById('segClienteNombre').textContent = nombre;
  const seccion = document.getElementById('seccionHistorialSeg');
  seccion.style.display = 'block';
  seccion.scrollIntoView({ behavior: 'smooth', block: 'start' });

  const tbody = document.getElementById('tablaHistorialSeg');
  tbody.innerHTML = `<tr><td colspan="8" class="text-center link-muted py-2">Cargando...</td></tr>`;

  try {
    const rows = await apiGet(`/api/clientes/${idCliente}/historial-segmento`);
    if (!Array.isArray(rows) || !rows.length) {
      tbody.innerHTML = `<tr><td colspan="8" class="text-center link-muted py-4">Sin historial. Pulsa "Recalcular todos" primero.</td></tr>`;
      return;
    }
    tbody.innerHTML = rows.map((r, i) => {
      const esActual  = i === 0;
      const tipoTag   = r.ajustado_manual
        ? `<span style="color:var(--purple-light);font-weight:600;"><i class="fa-solid fa-pen me-1"></i>Manual</span>`
        : `<span class="link-muted">Auto</span>`;
      const colorFrec  = r.segmento_frecuencia === 'Frecuente' ? 'var(--green)'
                       : r.segmento_frecuencia === 'Regular'   ? 'var(--gold)' : 'var(--text-dim)';
      const colorGasto = r.segmento_gasto === 'Alto gasto' ? 'var(--green)'
                       : r.segmento_gasto === 'Gasto medio' ? 'var(--gold)' : 'var(--text-dim)';
      return `
        <tr style="${esActual ? 'background:rgba(0,229,160,.05);' : ''}">
          <td style="font-size:.8rem;">
            ${new Date(r.fecha_calculo).toLocaleString('es-ES')}
            ${esActual ? '<span class="ms-1" style="color:var(--green);font-size:.7rem;">● actual</span>' : ''}
          </td>
          <td><span style="color:${colorFrec};font-weight:600;">${r.segmento_frecuencia}</span></td>
          <td><span style="color:${colorGasto};font-weight:600;">${r.segmento_gasto}</span></td>
          <td class="text-center">${r.total_visitas}</td>
          <td class="text-end">S/ ${parseFloat(r.gasto_acumulado || 0).toFixed(2)}</td>
          <td>${tipoTag}</td>
          <td style="font-size:.8rem;">${r.ajustado_por_nombre || '—'}</td>
          <td style="font-size:.8rem;color:var(--text-dim);">${r.motivo_ajuste || '—'}</td>
        </tr>`;
    }).join('');
  } catch (e) {
    console.error(e);
    tbody.innerHTML = `<tr><td colspan="8" class="text-center link-muted py-4">Error al cargar historial.</td></tr>`;
  }
}

function cerrarHistorialSeg() {
  document.getElementById('seccionHistorialSeg').style.display = 'none';
}

function abrirAjusteSegmento(idCliente, nombre, frecActual, gastoActual) {
  document.getElementById('ajusteSegIdCliente').value     = idCliente;
  document.getElementById('ajusteSegClienteNombre').textContent = `Ajustar: ${nombre}`;
  document.getElementById('ajusteSegFrecuencia').value    = frecActual;
  document.getElementById('ajusteSegGasto').value         = gastoActual;
  document.getElementById('ajusteSegMotivo').value        = '';
  new bootstrap.Modal(document.getElementById('modalAjusteSegmento')).show();
}

async function guardarAjusteSegmento() {
  const id         = document.getElementById('ajusteSegIdCliente').value;
  const frecuencia = document.getElementById('ajusteSegFrecuencia').value;
  const gasto      = document.getElementById('ajusteSegGasto').value;
  const motivo     = document.getElementById('ajusteSegMotivo').value.trim();

  const res = await fetch(`/api/clientes/${id}/segmento`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ segmento_frecuencia: frecuencia, segmento_gasto: gasto, motivo })
  });
  const data = await res.json();
  if (!res.ok) return mostrarAlerta('Error: ' + (data.detail || data.error));

  mostrarAlerta('Segmento ajustado correctamente.');
  bootstrap.Modal.getInstance(document.getElementById('modalAjusteSegmento')).hide();
  await loadSegmentacion();

  // Refrescar historial si estaba abierto para este cliente
  const seccion = document.getElementById('seccionHistorialSeg');
  if (seccion.style.display !== 'none') {
    const nombre = document.getElementById('segClienteNombre').textContent;
    await verHistorialSegmento(id, nombre);
  }
}
