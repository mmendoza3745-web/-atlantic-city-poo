'use strict';

const API_URL = '';
let token = localStorage.getItem('ac_token');
let usuario = JSON.parse(localStorage.getItem('ac_user') || 'null');
let sesionInicio = null;
let juegoActual = { id: null, nombre: '', montoSugerido: 0, categoria: '' };
let promocionesCache = [];
let saldoInicial = 0;

// ── Helpers HTTP ──────────────────────────────────────────────────────────────
async function manejarRespuesta(res) {
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(data.detail || data.error || `Error ${res.status}`);
    err.data = data;
    throw err;
  }
  return data;
}

async function apiGet(path) {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { 'Authorization': `Bearer ${token}` }
  });
  return manejarRespuesta(res);
}

async function apiPost(path, body) {
  const res = await fetch(`${API_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
    body: JSON.stringify(body)
  });
  return manejarRespuesta(res);
}

async function apiPut(path, body) {
  const res = await fetch(`${API_URL}${path}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
    body: JSON.stringify(body)
  });
  return manejarRespuesta(res);
}

async function apiDelete(path, body) {
  const res = await fetch(`${API_URL}${path}`, {
    method: 'DELETE',
    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
    body: JSON.stringify(body || {})
  });
  return manejarRespuesta(res);
}

// ── Auth ──────────────────────────────────────────────────────────────────────
function setAuthTab(tab, e) {
  document.querySelectorAll('.auth-tab').forEach(t => t.classList.remove('active'));
  if (e && e.target) e.target.classList.add('active');
  document.getElementById('formLogin').style.display = tab === 'login' ? 'block' : 'none';
  document.getElementById('formRegistro').style.display = tab === 'registro' ? 'block' : 'none';
  hideAlert();
}

function showAlert(msg, type) {
  const box = document.getElementById('alertBox');
  if (!box) return;
  box.className = `alert alert-${type || 'danger'}`;
  box.textContent = msg;
  box.style.display = 'block';
}

function hideAlert() {
  const box = document.getElementById('alertBox');
  if (box) box.style.display = 'none';
}

async function handleLogin(e) {
  e.preventDefault();
  hideAlert();
  const correo = document.getElementById('loginCorreo').value;
  const contrasena = document.getElementById('loginPass').value;
  try {
    const res = await fetch(`${API_URL}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ correo, contrasena })
    });
    const data = await res.json();
    if (!res.ok) return showAlert(data.error || 'Error al iniciar sesión');
    if (data.usuario.tipo_usuario !== 'cliente')
      return showAlert('Esa cuenta es de empleado. Usa el portal de empleados.');
    iniciarSesion(data);
  } catch {
    showAlert('Error de conexión con el servidor.');
  }
}

async function handleRegistro(e) {
  e.preventDefault();
  hideAlert();
  const payload = {
    correo: document.getElementById('regCorreo').value,
    contrasena: document.getElementById('regPass').value,
    nombre: document.getElementById('regNombre').value,
    apellido: document.getElementById('regApellido').value,
    telefono: document.getElementById('regTelefono').value,
    direccion: document.getElementById('regDireccion').value,
    fecha_nacimiento: document.getElementById('regNacimiento').value,
    dni: document.getElementById('regDni').value,
    tipo: 'cliente'
  };
  try {
    const res = await fetch(`${API_URL}/api/auth/registro`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) return showAlert(data.error || 'Error al registrarse');
    showAlert('¡Cuenta creada! Ahora inicia sesión.', 'success');
    setTimeout(() => setAuthTab('login'), 1200);
  } catch {
    showAlert('Error de conexión.');
  }
}

function iniciarSesion(data) {
  token = data.token;
  usuario = data.usuario;
  localStorage.setItem('ac_token', token);
  localStorage.setItem('ac_user', JSON.stringify(usuario));
  document.getElementById('vistaAuth').style.display = 'none';
  document.getElementById('vistaPrincipal').style.display = 'block';
  sesionInicio = Date.now();
  initApp();
}

function logout() {
  localStorage.removeItem('ac_token');
  localStorage.removeItem('ac_user');
  location.reload();
}

// ── Arranque de la app ────────────────────────────────────────────────────────
async function initApp() {
  if (!usuario) return logout();

  // Mostrar nombre y tier en sidebar/topbar
  document.getElementById('nombreCliente').textContent =
    `${usuario.nombre} ${usuario.apellido ? usuario.apellido[0] + '.' : ''}`;
  document.getElementById('nombreSaludo').textContent = usuario.nombre;
  document.getElementById('tierCliente').textContent = usuario.tier || 'Bronze';
  document.getElementById('badgeTier').textContent = (usuario.tier || 'BRONZE').toUpperCase();
  document.getElementById('fidelityTier').textContent = usuario.tier || 'Bronze';

  await Promise.all([
    cargarDatosCliente(),
    cargarJuegos(),
    cargarPromociones(),
    cargarSugerencias(),
    cargarMovimientos(),
    cargarHistorialApuestas(),
    cargarVisitas(),
    cargarReclamos(),
    cargarComunicaciones(),
    cargarStats(),
    cargarPerfil()
  ]);
  iniciarTemporizador();
}

// Arranque si ya hay sesión guardada
window.addEventListener('DOMContentLoaded', async () => {
  // Cargar total juegos activos en el subtítulo del login
  try {
    const stats = await fetch('/api/publico/stats').then(r => r.json()).catch(() => ({}));
    const el = document.getElementById('subtotalJuegos');
    if (el) el.textContent = `${stats.juegos_activos || 0} juegos disponibles ahora mismo`;
  } catch {/* silencioso */ }

  if (token && usuario) {
    document.getElementById('vistaAuth').style.display = 'none';
    document.getElementById('vistaPrincipal').style.display = 'block';
    sesionInicio = Date.now();
    initApp();
  }
});

// ── Datos del cliente ─────────────────────────────────────────────────────────
async function cargarDatosCliente() {
  try {
    const data = await apiGet('/api/clientes/mis-datos');
    if (data.error) return;
    if (!saldoInicial) saldoInicial = parseFloat(data.saldo);

    const fmt = parseFloat(data.saldo).toFixed(2);
    document.getElementById('saldoActual').innerHTML =
      `<i class="fa-solid fa-coins" style="color:var(--gold)"></i> S/ ${fmt}`;
    document.getElementById('saldoDisponible').textContent = `S/ ${fmt}`;

    const delta = saldoInicial ? ((data.saldo - saldoInicial) / saldoInicial) * 100 : 0;
    const deltaEl = document.getElementById('walletDelta');
    deltaEl.innerHTML =
      `<i class="fa-solid fa-arrow-${delta >= 0 ? 'up' : 'down'} me-1"></i>` +
      `${delta >= 0 ? '+' : ''}${delta.toFixed(1)}% vs inicio`;
    deltaEl.style.color = delta >= 0 ? 'var(--green)' : 'var(--red)';

    const xpPct = Math.min((data.xp_total / (data.xp_para_siguiente || 1000)) * 100, 100);
    document.getElementById('xpFill').style.width = `${xpPct}%`;
    document.getElementById('xpLabel').textContent =
      `${data.xp_total.toLocaleString()} / ${(data.xp_para_siguiente || 1000).toLocaleString()} XP`;
  } catch (e) { console.error(e); }
}

// ── Juegos ────────────────────────────────────────────────────────────────────
const CATEGORIA_INFO = {
  slots: { label: 'Slots', clase: 'thumb-6', icon: 'fa-solid fa-coins' },
  ruleta: { label: 'Ruleta', clase: 'thumb-1', icon: 'fa-solid fa-circle-dot' },
  blackjack: { label: 'Blackjack', clase: 'thumb-3', icon: 'fa-solid fa-diamond' },
  poker: { label: 'Poker', clase: 'thumb-4', icon: 'fa-solid fa-heart' },
  baccarat: { label: 'Baccarat', clase: 'thumb-2', icon: 'fa-solid fa-gem' },
  craps: { label: 'Dados', clase: 'thumb-5', icon: 'fa-solid fa-dice' },
  otro: { label: 'Otro', clase: 'thumb-1', icon: 'fa-solid fa-star' }
};

async function cargarJuegos() {
  try {
    const juegos = await apiGet('/api/juegos');
    const grid = document.getElementById('gameGrid');
    if (!juegos.length) { grid.innerHTML = '<p class="link-muted">No hay juegos activos.</p>'; return; }
    grid.innerHTML = juegos.map(j => {
      const info = CATEGORIA_INFO[j.categoria] || CATEGORIA_INFO.otro;
      const fondo = j.imagen_url
        ? `style="background-image:url('${j.imagen_url}');background-size:cover;background-position:center;"`
        : '';
      return `
      <div class="game-card" onclick="abrirApuesta(${j.id},'${j.nombre.replace(/'/g, "\\'")}',${j.min_apuesta},'${j.categoria}')">
        <div class="game-thumb ${j.imagen_url ? '' : info.clase}" ${fondo}>
        <button class="btn-info-juego" onclick="event.stopPropagation(); verDetalleJuego(${j.id})" title="Ver detalle" style="position:absolute;top:10px;left:10px;z-index:3;background:rgba(0,0,0,.5);border:none;color:#fff;width:28px;height:28px;border-radius:50%;">
          <i class="fa-solid fa-circle-info"></i>
        </button>
          <i class="${info.icon}" style="position:absolute;top:14px;right:14px;font-size:1.4rem;opacity:.35;z-index:2;"></i>
          <span>${info.label}</span>
        </div>
        <div class="card-foot">
          <div class="name">${j.nombre}</div>
          <div class="meta">
            <span><i class="fa-solid fa-coins" style="font-size:.65rem;color:var(--gold)"></i> Min S/ ${j.min_apuesta}</span>
            <span><i class="fa-solid fa-chart-line" style="font-size:.65rem;color:var(--cyan)"></i> ${j.win_rate}%</span>
          </div>
        </div>
      </div>`;
    }).join('');
  } catch (e) { console.error(e); }
}

// ── Detalle de juego (GET /api/juegos/:id) ─────────────────────────────────────
let detalleJuegoActual = null;

async function verDetalleJuego(id) {
  const modal = new bootstrap.Modal(document.getElementById('modalDetalleJuego'));
  const body = document.getElementById('bodyDetalleJuego');
  document.getElementById('tituloDetalleJuego').textContent = 'Detalle del juego';
  body.innerHTML = '<div class="text-center py-4"><i class="fa-solid fa-spinner fa-spin"></i> Cargando...</div>';
  modal.show();

  try {
    const j = await apiGet(`/api/juegos/${id}`);
    if (j.error) {
      body.innerHTML = `<p class="link-muted">${j.error}</p>`;
      document.getElementById('btnApostarDesdeDetalle').style.display = 'none';
      return;
    }
    detalleJuegoActual = j;
    const info = CATEGORIA_INFO[j.categoria] || CATEGORIA_INFO.otro;
    document.getElementById('tituloDetalleJuego').textContent = j.nombre;
    document.getElementById('btnApostarDesdeDetalle').style.display = j.estado === 'activo' ? 'block' : 'none';

    body.innerHTML = `
      <div class="text-center mb-3">
        <i class="${info.icon}" style="font-size:2rem;color:var(--gold)"></i>
        <div class="mt-2"><span class="estado-tag estado-${j.estado === 'activo' ? 'resuelto' : 'rechazado'}">${j.estado}</span></div>
      </div>
      <p class="mb-3">${j.descripcion || 'Sin descripción disponible.'}</p>
      <div class="row g-2 text-center">
        <div class="col-6"><div class="meta"><i class="fa-solid fa-coins" style="color:var(--gold)"></i> Min: S/ ${j.min_apuesta}</div></div>
        <div class="col-6"><div class="meta"><i class="fa-solid fa-coins" style="color:var(--gold)"></i> Max: S/ ${j.max_apuesta}</div></div>
        <div class="col-6"><div class="meta"><i class="fa-solid fa-chart-line" style="color:var(--cyan)"></i> Win rate: ${j.win_rate}%</div></div>
        <div class="col-6"><div class="meta"><i class="fa-solid fa-wave-square" style="color:var(--cyan)"></i> Volatilidad: ${j.volatilidad}</div></div>
      </div>`;
  } catch (e) {
    body.innerHTML = '<p class="link-muted">Error al cargar el juego.</p>';
    console.error(e);
  }
}

function apostarDesdeDetalle() {
  if (!detalleJuegoActual) return;
  bootstrap.Modal.getInstance(document.getElementById('modalDetalleJuego')).hide();
  abrirApuesta(detalleJuegoActual.id, detalleJuegoActual.nombre, detalleJuegoActual.min_apuesta, detalleJuegoActual.categoria);
}

// ── Promociones ───────────────────────────────────────────────────────────────
async function cargarPromociones() {
  try {
    promocionesCache = await apiGet('/api/promociones/mis-promociones');
    renderPromosMini();
    renderPromosFull();
    llenarSelectPromos();
  } catch (e) { console.error(e); }
}

// ── Sugerencias de promociones (GET /api/promociones/sugerencias) ───────────
async function cargarSugerencias() {
  try {
    const sugerencias = await apiGet('/api/promociones/sugerencias');
    const cont = document.getElementById('listaSugerencias');
    if (!Array.isArray(sugerencias) || !sugerencias.length) {
      cont.innerHTML = '<p class="link-muted">No hay sugerencias nuevas por ahora.</p>';
      return;
    }
    cont.innerHTML = sugerencias.map(p => `
      <div class="promo-mini">
        <div class="icon-wrap"><i class="fa-solid fa-star"></i></div>
        <div class="flex-grow-1">
          <div class="tit">${p.nombre}</div>
          <div class="desc">${p.descripcion}</div>
          <div class="meta">${p.motivo_sugerido}</div>
        </div>
        <span class="estado-tag estado-pendiente">${p.tipo}</span>
      </div>`).join('');
  } catch (e) { console.error(e); }
}

function renderPromosMini() {
  const cont = document.getElementById('listaPromos');
  const activas = promocionesCache.filter(p => p.estado_real === 'activa' && TIPOS_PROMO_APUESTA.includes(p.tipo));
  if (!activas.length) { cont.innerHTML = '<p class="link-muted">No tienes promociones activas para apostar.</p>'; return; }
  cont.innerHTML = activas.slice(0, 3).map(p => `
    <div class="promo-mini" onclick="seleccionarPromo(${p.id_promocion})" data-promo-id="${p.id_promocion}">
      <div class="icon-wrap"><i class="fa-solid fa-gift"></i></div>
      <div>
        <div class="tit">${p.nombre}</div>
        <div class="desc">${p.descripcion}</div>
        <div class="meta">${p.tipo === 'bono_porcentaje' ? '+' + (p.valor * 100).toFixed(0) + '%' : 'Activa'}</div>
      </div>
    </div>`).join('');
}

function renderPromosFull() {
  const cont = document.getElementById('listaPromocionesFull');
  if (!promocionesCache.length) { cont.innerHTML = '<p class="link-muted">No tienes promociones.</p>'; return; }
  cont.innerHTML = promocionesCache.map(p => `
    <div class="promo-mini ${p.estado_real === 'activa' ? '' : 'opacity-50'}">
      <div class="icon-wrap"><i class="fa-solid fa-gift"></i></div>
      <div class="flex-grow-1">
        <div class="tit">${p.nombre}</div>
        <div class="desc">${p.descripcion}</div>
        <div class="meta">${p.tipo} · Usos: ${p.usos_disponibles}</div>
      </div>
      <span class="estado-tag estado-${p.estado_real === 'activa' ? 'pendiente' : 'resuelto'}">${p.estado_real}</span>
    </div>`).join('');
}

// Tipos de promoción válidos al momento de APOSTAR (deben coincidir con
// TIPOS_PROMO_APUESTA en controllers/apuesta_controller.py)
const TIPOS_PROMO_APUESTA = ['apuesta_gratis', 'bono_porcentaje', 'tiradas_gratis', 'cashback', 'torneo'];
// Tipos de promoción válidos al momento de RECARGAR (deben coincidir con
// la validación de pago_controller.py, que solo acepta 'deposito_duplicado')
const TIPOS_PROMO_RECARGA = ['deposito_duplicado'];

function llenarSelectPromos() {
  const sel = document.getElementById('selectPromoApuesta');
  const selRecarga = document.getElementById('selectPromoRecarga');
  const activas = promocionesCache.filter(p => p.estado_real === 'activa');

  if (sel) {
    sel.innerHTML = '<option value="">-- Sin promoción --</option>';
    activas.filter(p => TIPOS_PROMO_APUESTA.includes(p.tipo)).forEach(p => {
      sel.innerHTML += `<option value="${p.id_promocion}">${p.nombre} (${p.tipo})</option>`;
    });
  }

  if (selRecarga) {
    selRecarga.innerHTML = '<option value="">-- Sin promoción --</option>';
    activas.filter(p => TIPOS_PROMO_RECARGA.includes(p.tipo)).forEach(p => {
      selRecarga.innerHTML += `<option value="${p.id_promocion}">${p.nombre} (${p.tipo})</option>`;
    });
  }
}

function seleccionarPromo(id) {
  document.querySelectorAll('.promo-mini').forEach(el => el.classList.remove('selected'));
  const card = document.querySelector(`.promo-mini[data-promo-id="${id}"]`);
  if (card) card.classList.add('selected');
  const sel = document.getElementById('selectPromoApuesta');
  if (sel) sel.value = id;
  mostrarToast('Promoción seleccionada', 'Se aplicará en tu próxima apuesta', true);
}

// ── Apuestas ──────────────────────────────────────────────────────────────────
function abrirApuesta(idJuego, nombre, minApuesta, categoria) {
  juegoActual = { id: idJuego, nombre, montoSugerido: minApuesta, categoria };
  document.getElementById('tituloJuegoApuesta').textContent = `Jugar: ${nombre}`;
  document.getElementById('montoApuesta').value = minApuesta;

  const visual = document.getElementById('gameVisual');
  const visuales = {
    slots: `<div class="slot-machine"><div class="slot-reel">🍒</div><div class="slot-reel">🍋</div><div class="slot-reel">💎</div></div>`,
    ruleta: `<div class="roulette-wheel stopped"><div class="roulette-pointer"></div></div>`,
    blackjack: `<div class="game-visual-generic">🃏</div>`,
    poker: `<div class="game-visual-generic">♠️</div>`,
    baccarat: `<div class="game-visual-generic">💎</div>`,
    craps: `<div class="game-visual-generic">🎲</div>`,
    otro: `<div class="game-visual-generic">🎰</div>`
  };
  visual.innerHTML = visuales[categoria] || visuales.otro;
  new bootstrap.Modal(document.getElementById('modalApuesta')).show();
}

async function confirmarApuesta() {
  const monto = parseFloat(document.getElementById('montoApuesta').value);
  const idPromo = document.getElementById('selectPromoApuesta').value || null;
  if (!monto || monto <= 0) return alert('Ingresa un monto válido');

  const btn = document.getElementById('btnConfirmarApuesta');
  const txt = document.getElementById('btnApuestaText');
  btn.disabled = true;
  txt.textContent = 'Procesando...';

  document.querySelectorAll('.slot-reel').forEach(el => el.classList.add('spinning'));
  document.querySelectorAll('.game-visual-generic').forEach(el => el.classList.add('spinning'));
  const wheel = document.querySelector('.roulette-wheel');
  if (wheel) wheel.classList.remove('stopped');

  setTimeout(async () => {
    try {
      const data = await apiPost('/api/apuestas', {
        id_juego: juegoActual.id, monto, id_promocion: idPromo
      });
      {
        const montoApostado = parseFloat(data.apuesta.monto).toFixed(2);
        const saldoFinal = parseFloat(data.saldo_actual).toFixed(2);
        const avisoTier = data.subio_tier ? ` 🎉 ¡Subiste a tier ${data.tier_actual}!` : '';

        if (data.premio) {
          const premioTotal = parseFloat(data.premio.monto);
          const multiplicador = parseFloat(data.premio.multiplicador).toFixed(2);
          const gananciaNeta = (premioTotal - parseFloat(montoApostado)).toFixed(2);
          const bono = parseFloat(data.premio.bono_extra || 0);

          let detalle = `Apostaste S/ ${montoApostado} · Multiplicador x${multiplicador} · Ganancia neta: +S/ ${gananciaNeta}`;
          if (bono > 0) detalle += ` (incluye bono S/ ${bono.toFixed(2)})`;
          detalle += ` · Saldo: S/ ${saldoFinal}`;
          detalle += avisoTier;

          mostrarToast(
            data.subio_tier ? `¡Ganaste S/ ${premioTotal.toFixed(2)} y subiste a ${data.tier_actual}!` : `¡Ganaste S/ ${premioTotal.toFixed(2)} en ${juegoActual.nombre}!`,
            detalle, true
          );
        } else {
          mostrarToast(
            data.subio_tier ? `Subiste a tier ${data.tier_actual}` : `Perdiste S/ ${montoApostado} en ${juegoActual.nombre}`,
            `Apostaste S/ ${montoApostado} y no hubo premio · Saldo: S/ ${saldoFinal}${avisoTier}`,
            data.subio_tier ? true : false
          );
        }
        await cargarDatosCliente();
        await cargarMovimientos();
        await cargarHistorialApuestas();
        await cargarStats();
        await cargarPromociones();
      }
    } catch (e) {
      mostrarToast('Error', (e && e.message) || 'No se pudo procesar la apuesta', false);
    }
    bootstrap.Modal.getInstance(document.getElementById('modalApuesta')).hide();
    btn.disabled = false;
    txt.textContent = 'Confirmar apuesta';
    document.querySelectorAll('.slot-reel').forEach(el => el.classList.remove('spinning'));
    document.querySelectorAll('.game-visual-generic').forEach(el => el.classList.remove('spinning'));
    if (wheel) wheel.classList.add('stopped');
  }, 1500);
}

// ── Pagos ─────────────────────────────────────────────────────────────────────
async function confirmarRecarga() {
  const monto = parseFloat(document.getElementById('montoRecarga').value);
  const metodo = document.getElementById('metodoRecarga').value;
  const idPromo = document.getElementById('selectPromoRecarga')?.value || null;
  if (!monto || monto <= 0) return alert('Monto inválido');

  let data;
  try {
    data = await apiPost('/api/pagos/recargar', { monto, metodo, id_promocion: idPromo });
  } catch (e) {
    return mostrarToast('Error', (e && e.message) || 'No se pudo procesar la recarga', false);
  }

  // Actualizar saldo inmediatamente con la respuesta del servidor
  const nuevoSaldo = parseFloat(data.saldo_actual).toFixed(2);
  document.getElementById('saldoActual').innerHTML =
    `<i class="fa-solid fa-coins" style="color:var(--gold)"></i> S/ ${nuevoSaldo}`;
  document.getElementById('saldoDisponible').textContent = `S/ ${nuevoSaldo}`;

  const bono = parseFloat(data.bono_aplicado || 0);
  const detalleBono = bono > 0 ? ` (incluye bono de S/ ${bono.toFixed(2)} por promoción)` : '';
  mostrarToast('Recarga exitosa', `Nuevo saldo: S/ ${nuevoSaldo}${detalleBono}`, true);
  bootstrap.Modal.getInstance(document.getElementById('modalRecarga')).hide();
  document.getElementById('montoRecarga').value = '';

  // Refrescar movimientos, perfil y promociones (la usada puede haberse agotado)
  await cargarMovimientos();
  await cargarDatosCliente();
  await cargarPromociones();
}

async function confirmarRetiro() {
  const monto = parseFloat(document.getElementById('montoRetiro').value);
  const metodo = document.getElementById('metodoRetiro').value;
  if (!monto || monto <= 0) return alert('Monto inválido');

  const data = await apiPost('/api/pagos/retirar', { monto, metodo });
  if (data.error) return alert(data.error);

  // Actualizar saldo inmediatamente con la respuesta del servidor
  const nuevoSaldo = parseFloat(data.saldo_actual).toFixed(2);
  document.getElementById('saldoActual').innerHTML =
    `<i class="fa-solid fa-coins" style="color:var(--gold)"></i> S/ ${nuevoSaldo}`;
  document.getElementById('saldoDisponible').textContent = `S/ ${nuevoSaldo}`;

  mostrarToast('Retiro solicitado', data.mensaje, true);
  bootstrap.Modal.getInstance(document.getElementById('modalRetiro')).hide();
  document.getElementById('montoRetiro').value = '';

  // Refrescar movimientos en segundo plano
  await cargarMovimientos();
  await cargarDatosCliente();
}

// ── Movimientos ───────────────────────────────────────────────────────────────
async function cargarMovimientos() {
  try {
    const movs = await apiGet('/api/movimientos');
    const tbody = document.getElementById('tablaMovimientos');
    if (!movs.length) {
      tbody.innerHTML = `<tr><td colspan="5" class="text-center link-muted py-4">Sin movimientos registrados</td></tr>`;
    } else {
      tbody.innerHTML = movs.slice(0, 50).map(m => `
        <tr>
          <td>${new Date(m.fecha).toLocaleString('es-ES')}</td>
          <td><span class="mov-tag mov-${m.tipo}" title="${m.tipo_descripcion || ''}">${m.tipo}</span></td>
          <td>${m.detalle}</td>
          <td class="text-end" style="color:${m.monto >= 0 ? 'var(--green)' : 'var(--red)'}">
            ${m.monto >= 0 ? '+' : ''}S/ ${parseFloat(m.monto).toFixed(2)}
          </td>
          <td class="text-end">S/ ${parseFloat(m.saldo_resultante).toFixed(2)}</td>
        </tr>`).join('');
    }
  } catch (e) { console.error(e); }
  await cargarResumenMovimientos();
}

// Etiquetas legibles para cada tipo de movimiento (coinciden con el ENUM de la tabla `movimientos`)
const RESUMEN_MOVIMIENTOS_LABELS = {
  apuesta: 'Apostado',
  premio: 'Premios ganados',
  recarga: 'Recargas',
  retiro: 'Retiros',
  bono: 'Bonos',
  ajuste: 'Ajustes',
  reversion: 'Reversiones',
  cashback: 'Cashback'
};

async function cargarResumenMovimientos() {
  const cont = document.getElementById('resumenMovimientos');
  if (!cont) return;
  try {
    const resumen = await apiGet('/api/movimientos/resumen');
    if (!Array.isArray(resumen) || !resumen.length) {
      cont.innerHTML = '<p class="link-muted">Aún no hay movimientos registrados.</p>';
      return;
    }

    const neto = resumen.reduce((acc, r) => acc + parseFloat(r.total), 0);
    const totalMovs = resumen.reduce((acc, r) => acc + Number(r.cantidad), 0);

    const tarjetasPorTipo = resumen
      .slice()
      .sort((a, b) => Math.abs(parseFloat(b.total)) - Math.abs(parseFloat(a.total)))
      .map(r => {
        const total = parseFloat(r.total);
        const color = total >= 0 ? 'var(--green)' : 'var(--red)';
        const label = RESUMEN_MOVIMIENTOS_LABELS[r.tipo] || r.tipo;
        const cantidad = Number(r.cantidad);
        return `
          <div class="stat-card">
            <div class="label">${label}</div>
            <div class="value" style="color:${color}">${total >= 0 ? '+' : ''}S/ ${total.toFixed(2)}</div>
            <div class="sub">${cantidad} movimiento${cantidad === 1 ? '' : 's'}</div>
          </div>`;
      }).join('');

    cont.innerHTML = `
      <div class="stat-card stat-gold">
        <div class="label">Neto acumulado</div>
        <div class="value" style="color:${neto >= 0 ? 'var(--green)' : 'var(--red)'}">${neto >= 0 ? '+' : ''}S/ ${neto.toFixed(2)}</div>
        <div class="sub">${totalMovs} movimiento${totalMovs === 1 ? '' : 's'} en total</div>
      </div>
      ${tarjetasPorTipo}`;
  } catch (e) {
    console.error(e);
    cont.innerHTML = '<p class="link-muted">No se pudo cargar el resumen.</p>';
  }
}

// ── Historial de apuestas ────────────────────────────────────────────────────
async function cargarHistorialApuestas() {
  try {
    const historial = await apiGet('/api/apuestas/historial?limite=50');
    const tbody = document.getElementById('tablaHistorialApuestas');
    if (!Array.isArray(historial) || !historial.length) {
      tbody.innerHTML = `<tr><td colspan="5" class="text-center link-muted py-4">Aún no registras apuestas</td></tr>`;
      return;
    }
    tbody.innerHTML = historial.map(a => {
      const ganada = a.resultado === 'ganada';
      const perdida = a.resultado === 'perdida';
      const colorResultado = ganada ? 'var(--green)' : perdida ? 'var(--red)' : 'inherit';
      const premio = a.monto_premio ? `S/ ${parseFloat(a.monto_premio).toFixed(2)}` : '—';
      return `
      <tr>
        <td>${new Date(a.fecha_apuesta).toLocaleString('es-ES')}</td>
        <td>${a.juego_nombre}</td>
        <td>S/ ${parseFloat(a.monto).toFixed(2)}</td>
        <td><span class="mov-tag" style="color:${colorResultado}">${a.resultado}</span></td>
        <td class="text-end" style="color:${ganada ? 'var(--green)' : 'inherit'}">${premio}</td>
      </tr>`;
    }).join('');
  } catch (e) { console.error(e); }
}

// ── Reclamos ──────────────────────────────────────────────────────────────────
async function cargarReclamos() {
  try {
    const recs = await apiGet('/api/reclamos/mis-reclamos');
    const cont = document.getElementById('listaReclamos');
    if (!recs.length) { cont.innerHTML = '<p class="link-muted">No has registrado reclamos todavía.</p>'; return; }
    cont.innerHTML = recs.map(r => `
      <div class="claim-card">
        <div class="d-flex justify-content-between align-items-start">
          <div>
            <div style="font-weight:700;font-size:.95rem;">${r.motivo}</div>
            <div class="link-muted" style="font-size:.75rem;">
              ${r.codigo} · ${new Date(r.fecha_creacion).toLocaleString('es-ES')}
            </div>
          </div>
          <span class="estado-tag estado-${r.estado}">${r.estado}</span>
        </div>
        <p class="mt-2 mb-0" style="font-size:.85rem;color:var(--text-dim);">${r.descripcion}</p>
        ${r.respuesta_empleado
        ? `<div class="mt-2 p-2" style="background:rgba(0,219,233,.05);border-radius:8px;font-size:.8rem;">
               <strong>Respuesta:</strong> ${r.respuesta_empleado}
             </div>`
        : ''}
      </div>`).join('');
  } catch (e) { console.error(e); }
}

async function enviarReclamo() {
  const motivo = document.getElementById('motivoReclamo').value;
  const descripcion = document.getElementById('descReclamo').value.trim();
  if (!descripcion) return alert('Describe tu reclamo');
  const data = await apiPost('/api/reclamos', { motivo, descripcion });
  if (data.error) return alert(data.error);
  mostrarToast('Reclamo enviado', `Código: ${data.codigo}`, true);
  bootstrap.Modal.getInstance(document.getElementById('modalReclamo')).hide();
  document.getElementById('descReclamo').value = '';
  await cargarReclamos();
}

// ── Comunicaciones ────────────────────────────────────────────────────────────
async function cargarComunicaciones() {
  try {
    const rows = await apiGet('/api/comunicaciones/mis-comunicaciones');
    const cont = document.getElementById('listaComunicaciones');
    if (!cont) return;
    if (!Array.isArray(rows) || !rows.length) {
      cont.innerHTML = '<p class="link-muted">No tienes comunicaciones todavía.</p>';
      return;
    }
    cont.innerHTML = rows.map(c => `
      <div class="claim-card" id="comu-${c.id}">
        <div class="d-flex justify-content-between align-items-start">
          <div>
            <div style="font-weight:700;font-size:.95rem;">${c.asunto}</div>
            <div class="link-muted" style="font-size:.75rem;">
              ${c.tipo} · ${new Date(c.fecha_envio).toLocaleString('es-ES')}
              ${c.promocion_nombre ? ` · Promo: ${c.promocion_nombre}` : ''}
            </div>
          </div>
          <span class="estado-tag estado-${c.estado === 'leida' ? 'resuelto' : 'pendiente'}">${c.estado}</span>
        </div>
        <p class="mt-2 mb-2" style="font-size:.85rem;color:var(--text-dim);">${c.mensaje}</p>
        ${c.estado !== 'leida' ? `
          <button class="btn btn-sm" style="background:var(--cyan);color:#000;border:none;font-weight:600;"
                  onclick="marcarComunicacionLeida(${c.id})">Marcar como leída</button>` : ''}
      </div>`).join('');
  } catch (e) { console.error(e); }
}

async function marcarComunicacionLeida(id) {
  const data = await apiPut(`/api/comunicaciones/${id}/leida`, {});
  if (data.error) return alert(data.error);
  await cargarComunicaciones();
}

// ── Perfil del cliente ────────────────────────────────────────────────────────
async function cargarPerfil() {
  try {
    const data = await apiGet('/api/clientes/mis-datos');
    if (data.error) return;

    // Campos solo lectura
    const set = (id, val) => { const el = document.getElementById(id); if (el) el.value = val || ''; };
    set('perfilNombre', data.nombre);
    set('perfilApellido', data.apellido);
    set('perfilCorreo', data.correo);
    set('perfilDni', data.dni);

    // Campos editables — prellenar con lo que tiene guardado
    set('perfilTelefono', data.telefono);
    set('perfilDireccion', data.direccion);

    // Datos de cuenta
    const tier = document.getElementById('perfilTier');
    const saldo = document.getElementById('perfilSaldo');
    const fecha = document.getElementById('perfilFechaRegistro');
    if (tier) tier.textContent = data.tier || 'Bronze';
    if (saldo) saldo.textContent = `S/ ${parseFloat(data.saldo || 0).toFixed(2)}`;
    if (fecha) fecha.textContent = data.fecha_registro
      ? new Date(data.fecha_registro).toLocaleDateString('es-ES', { year: 'numeric', month: 'long', day: 'numeric' })
      : '—';

    // Ocultar alerta si estaba visible
    const alerta = document.getElementById('perfilAlerta');
    if (alerta) alerta.style.display = 'none';
  } catch (e) { console.error(e); }
}

async function guardarPerfil() {
  const telefono = document.getElementById('perfilTelefono').value.trim();
  const direccion = document.getElementById('perfilDireccion').value.trim();
  const alerta = document.getElementById('perfilAlerta');

  try {
    const res = await fetch('/api/clientes/actualizar', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({ telefono, direccion })
    });
    const data = await res.json();

    if (!res.ok || data.error) {
      alerta.className = 'alert alert-danger';
      alerta.textContent = data.error || 'Error al guardar los cambios.';
      alerta.style.display = 'block';
      return;
    }

    alerta.className = 'alert alert-success';
    alerta.textContent = '✓ Perfil actualizado correctamente.';
    alerta.style.display = 'block';
    setTimeout(() => { alerta.style.display = 'none'; }, 3000);

    await cargarDatosCliente();
  } catch (e) {
    alerta.className = 'alert alert-danger';
    alerta.textContent = 'Error de conexión.';
    alerta.style.display = 'block';
  }
}

async function cambiarCorreo() {
  const correoNuevo = document.getElementById('correoNuevo').value.trim();
  const correoConfirm = document.getElementById('correoNuevoConfirm').value.trim();
  const contrasena = document.getElementById('correoContrasena').value;
  const alerta = document.getElementById('correoAlerta');

  // Validaciones en el cliente
  if (!correoNuevo || !correoConfirm || !contrasena) {
    alerta.className = 'alert alert-danger';
    alerta.textContent = 'Completá todos los campos.';
    alerta.style.display = 'block';
    return;
  }
  if (correoNuevo !== correoConfirm) {
    alerta.className = 'alert alert-danger';
    alerta.textContent = 'Los correos no coinciden.';
    alerta.style.display = 'block';
    return;
  }

  try {
    const res = await fetch('/api/clientes/correo', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({ correo_nuevo: correoNuevo, contrasena })
    });
    const data = await res.json();

    if (!res.ok || data.error) {
      alerta.className = 'alert alert-danger';
      alerta.textContent = data.error || 'Error al cambiar el correo.';
      alerta.style.display = 'block';
      return;
    }

    // Limpiar campos
    document.getElementById('correoNuevo').value = '';
    document.getElementById('correoNuevoConfirm').value = '';
    document.getElementById('correoContrasena').value = '';

    alerta.className = 'alert alert-success';
    alerta.textContent = `✓ Correo actualizado a ${data.correo_nuevo}. Cerrando sesión...`;
    alerta.style.display = 'block';

    // Actualizar correo en el perfil visible
    const elCorreo = document.getElementById('perfilCorreo');
    if (elCorreo) elCorreo.value = data.correo_nuevo;

    // Cerrar sesión tras 2 segundos para que el cliente inicie con el nuevo correo
    setTimeout(() => logout(), 2000);
  } catch (e) {
    alerta.className = 'alert alert-danger';
    alerta.textContent = 'Error de conexión.';
    alerta.style.display = 'block';
  }
}

// ── Eliminar cuenta (DELETE /api/clientes/mi-cuenta) ────────────────────────────
function abrirModalEliminarCuenta() {
  const el = document.getElementById('eliminarCuentaContrasena');
  const alerta = document.getElementById('eliminarCuentaAlerta');
  if (el) el.value = '';
  if (alerta) alerta.style.display = 'none';
  openModal('modalEliminarCuenta');
}

async function confirmarEliminarCuenta() {
  const contrasena = document.getElementById('eliminarCuentaContrasena').value;
  const alerta = document.getElementById('eliminarCuentaAlerta');
  const btn = document.getElementById('btnConfirmarEliminarCuenta');

  if (!contrasena) {
    alerta.className = 'alert alert-danger';
    alerta.textContent = 'Ingresá tu contraseña para confirmar.';
    alerta.style.display = 'block';
    return;
  }

  btn.disabled = true;
  try {
    const data = await apiDelete('/api/clientes/mi-cuenta', { contrasena });

    alerta.className = 'alert alert-success';
    alerta.textContent = data.mensaje || 'Cuenta eliminada correctamente. Cerrando sesión...';
    alerta.style.display = 'block';

    setTimeout(() => logout(), 1800);
  } catch (e) {
    alerta.className = 'alert alert-danger';
    alerta.textContent = e.data?.detail || e.message || 'No se pudo eliminar la cuenta.';
    alerta.style.display = 'block';
    btn.disabled = false;
  }
}

// ── Visitas (GET /api/clientes/mis-visitas) ─────────────────────────────────────
async function cargarVisitas() {
  try {
    const visitas = await apiGet('/api/clientes/mis-visitas?limite=20');
    const tbody = document.getElementById('tablaVisitas');
    if (!tbody) return;
    if (!Array.isArray(visitas) || !visitas.length) {
      tbody.innerHTML = `<tr><td colspan="5" class="text-center link-muted py-4">Sin visitas registradas</td></tr>`;
      return;
    }
    tbody.innerHTML = visitas.map(v => `
      <tr>
        <td>${new Date(v.fecha_entrada).toLocaleString('es-ES')}</td>
        <td>${v.dispositivo || '—'}</td>
        <td>${v.navegador || '—'}</td>
        <td>${v.sistema_operativo || '—'}</td>
        <td>${v.pagina_ultima || '—'}</td>
      </tr>`).join('');
  } catch (e) { console.error(e); }
}

// ── Stats ─────────────────────────────────────────────────────────────────────
async function cargarStats() {
  try {
    const data = await apiGet('/api/clientes/estadisticas');
    const s = data.estadisticas || {};
    document.getElementById('statApuestas').textContent = (s.total_apuestas || 0).toLocaleString();
    document.getElementById('statApuestasSub').textContent = `En ${s.juegos_distintos || 0} título(s)`;
    const ganado = parseFloat(s.total_premios || 0);
    document.getElementById('statGanado').textContent = `S/ ${ganado.toFixed(2)}`;
    document.getElementById('statGanadoSub').textContent = ganado > 0 ? '¡Buena racha!' : 'Sin premios todavía';
    const racha = data.mejor_racha;
    document.getElementById('statRacha').textContent = racha ? `X${Math.round(racha.multiplicador)}` : 'X0';
    document.getElementById('statRachaSub').textContent = racha ? `En ${racha.juego}` : 'Aún sin premios';
  } catch (e) { console.error(e); }
}

// ── UI helpers ────────────────────────────────────────────────────────────────
function navigateTo(id) {
  document.querySelectorAll('.panel-view').forEach(p => p.classList.remove('active'));
  const t = document.getElementById(id);
  if (t) t.classList.add('active');
  document.querySelectorAll('.side-link, .top-nav .nav-link').forEach(l => l.classList.remove('active'));
  document.querySelectorAll(`[onclick*="${id}"]`).forEach(l => l.classList.add('active'));
  if (window.innerWidth < 992) toggleSidebar(false);
}

function openModal(id) {
  new bootstrap.Modal(document.getElementById(id)).show();
}

function toggleSidebar(force) {
  const sb = document.getElementById('sidebar');
  if (!sb) return;
  sb.classList.toggle('open', force !== undefined ? force : !sb.classList.contains('open'));
}

function mostrarToast(titulo, detalle, esPremio) {
  const toast = document.getElementById('toastPremio');
  if (!toast) return;
  document.getElementById('toastTitulo').textContent = titulo;
  document.getElementById('toastDetalle').textContent = detalle;
  const icon = document.getElementById('toastIcon');
  icon.className = `fa-solid ${esPremio ? 'fa-trophy' : 'fa-circle-info'} icon`;
  icon.style.color = esPremio ? 'var(--gold)' : 'var(--text-dim)';
  toast.classList.toggle('perdida', !esPremio);
  toast.style.display = 'block';
}

function cerrarToast() {
  const toast = document.getElementById('toastPremio');
  if (toast) toast.style.display = 'none';
}
function iniciarTemporizador() {
  setInterval(() => {
    if (!sesionInicio) return;
    const diff = Date.now() - sesionInicio;
    const h = Math.floor(diff / 3600000);
    const m = Math.floor((diff % 3600000) / 60000);
    const el = document.getElementById('sesionTimer');
    if (el) el.textContent = `Sesión: ${h}h ${String(m).padStart(2, '0')}m`;
  }, 30000);
}