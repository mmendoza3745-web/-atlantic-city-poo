import os
import sys
from datetime import datetime

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

load_dotenv()

# ── Asegurar que los imports relativos funcionen desde este directorio ────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from middleware.visita import RegistrarVisitaMiddleware
from middleware.rate_limit import limiter  # instancia compartida (ver middleware/rate_limit.py)
from routes import (
    auth, clientes, apuestas, movimientos, reclamos,
    juegos, promociones, pagos, empleados, comunicaciones,
    publico, web, torneos
)

# ── Clases POO disponibles (importadas para validar que arrancan sin errores) ─
from models.apuesta       import ApuestaModel        # noqa: F401
from models.cliente       import ClienteModel        # noqa: F401
from models.usuario       import UsuarioModel        # noqa: F401
from models.promocion     import PromocionModel      # noqa: F401
from models.juego         import JuegoModel          # noqa: F401
from models.movimiento    import MovimientoModel     # noqa: F401
from models.pago          import PagoModel           # noqa: F401
from models.reclamo       import ReclamoModel        # noqa: F401
from models.comunicacion  import ComunicacionModel   # noqa: F401
from models.empleado      import EmpleadoModel       # noqa: F401
from models.torneo        import TorneoModel         # noqa: F401
from models.segmentacion  import SegmentacionModel   # noqa: F401
from models.efectividad_promo import EfectividadPromoModel  # noqa: F401

from controllers.auth_controller         import AuthController         # noqa: F401
from controllers.cliente_controller      import ClienteController      # noqa: F401
from controllers.apuesta_controller      import ApuestaController      # noqa: F401
from controllers.pago_controller         import PagoController         # noqa: F401
from controllers.reclamo_controller      import ReclamoController      # noqa: F401
from controllers.comunicacion_controller import ComunicacionController # noqa: F401
from controllers.empleado_controller     import EmpleadoController     # noqa: F401
from controllers.juego_controller        import JuegoController        # noqa: F401
from controllers.movimiento_controller   import MovimientoController   # noqa: F401
from controllers.promocion_controller    import PromocionController    # noqa: F401
from controllers.torneo_controller       import TorneoController       # noqa: F401
from controllers.segmentacion_controller import SegmentacionController # noqa: F401
from controllers.efectividad_controller  import EfectividadController  # noqa: F401
from controllers.publico_controller      import PublicoController      # noqa: F401
from controllers.web_controller          import WebController          # noqa: F401

app = FastAPI(
    title="Atlantic City Casino API",
    version="2.0.0",
    description=(
        "Sistema de casino Atlantic City — Arquitectura MVC con POO en Python y FastAPI.\n\n"
        "**Capas:**\n"
        "- `models/`      → clases de datos y acceso a BD (XModel)\n"
        "- `controllers/` → clases de lógica de negocio (XController)\n"
        "- `routes/`      → endpoints FastAPI que delegan a XController\n"
        "- `middleware/`  → autenticación JWT, rate limiting, registro de visitas\n"
    ),
)

# Adjuntar limiter al estado de la app
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS ─────────────────────────────────────────────────────────────────────
# En desarrollo se permite cualquier origen. En producción define ALLOWED_ORIGINS
# en el .env como una lista separada por comas, ej:
#   ALLOWED_ORIGINS=https://atlanticcity.com,https://admin.atlanticcity.com
#
# Nota: allow_origins=["*"] es incompatible con allow_credentials=True en los
# navegadores modernos (spec CORS). Como el frontend usa Authorization: Bearer
# (no cookies), allow_credentials se desactiva cuando el origen es wildcard.
_raw_origins = os.getenv("ALLOWED_ORIGINS", "")
_allow_origins = [o.strip() for o in _raw_origins.split(",") if o.strip()]
_is_wildcard   = not _allow_origins  # sin variable → desarrollo, wildcard

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allow_origins if _allow_origins else ["*"],
    allow_credentials=not _is_wildcard,   # True solo cuando hay orígenes explícitos
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Registro de visitas (middleware personalizado) ───────────────────────────
app.add_middleware(RegistrarVisitaMiddleware)

# ── Cabecera Cache-Control en todas las respuestas /api/ ─────────────────────
# Equivale al app.use('/api/', (req, res, next) => res.set('Cache-Control', 'no-store')) de Express
@app.middleware("http")
async def no_cache_api(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response

# ── Archivos estáticos (views: HTML + CSS + JS del navegador) ────────────────
# Equivalente al express.static(path.join(__dirname, 'views')) de Express
VIEWS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "views")
if os.path.exists(VIEWS_DIR):
    # Monta css/, js/, images/ directamente para que las rutas del HTML funcionen
    for sub in ("css", "js", "images"):
        sub_path = os.path.join(VIEWS_DIR, sub)
        if os.path.exists(sub_path):
            app.mount(f"/{sub}", StaticFiles(directory=sub_path), name=sub)
    # Monta la raíz de views como /static (fallback)
    app.mount("/static", StaticFiles(directory=VIEWS_DIR), name="static")

# ── Rutas públicas (sin token) ───────────────────────────────────────────────
app.include_router(publico.router, prefix="/api/publico")

# ── Rutas API ────────────────────────────────────────────────────────────────
app.include_router(auth.router,           prefix="/api/auth")
app.include_router(clientes.router,       prefix="/api/clientes")
app.include_router(juegos.router,         prefix="/api/juegos")
app.include_router(apuestas.router,       prefix="/api/apuestas")
app.include_router(promociones.router,    prefix="/api/promociones")
app.include_router(movimientos.router,    prefix="/api/movimientos")
app.include_router(reclamos.router,       prefix="/api/reclamos")
app.include_router(pagos.router,          prefix="/api/pagos")
app.include_router(empleados.router,      prefix="/api/empleados")
app.include_router(comunicaciones.router, prefix="/api/comunicaciones")
app.include_router(torneos.router,        prefix="/api/torneos")

# ── Health check ─────────────────────────────────────────────────────────────
@app.get("/api/health")
async def health():
    return {"status": "OK", "timestamp": datetime.utcnow().isoformat()}

# ── Rutas Web (sirven HTML estático) ─────────────────────────────────────────
app.include_router(web.router)

# ── Manejador de errores global ───────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print(f"[ERROR] {exc}")
    return JSONResponse(status_code=500, content={"error": "Error interno del servidor."})


# ── Punto de entrada ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 3000))
    print(f"  Atlantic City Casino  ->  http://localhost:{port}")
    print(f"  Cliente              ->  http://localhost:{port}/")
    print(f"  Empleado             ->  http://localhost:{port}/empleado")
    print(f"  API Docs (Swagger)   ->  http://localhost:{port}/docs")
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
