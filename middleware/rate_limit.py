"""
rate_limit.py — Instancia compartida del limitador (slowapi = equivalente a express-rate-limit)

Se define en un módulo separado (en vez de directamente en main.py) para que
routes/auth.py pueda importarla y aplicar el límite reforzado de login/registro
sin generar un import circular con main.py.

Equivalente exacto al server.js original:
  · limiter      -> 200 solicitudes / 15 min  (límite general, aplicado en main.py sobre /api/)
  · auth_limiter  -> 10 solicitudes / 15 min   (límite reforzado, aplicado solo en /login y /registro)
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

# Límite general: 200 req / 15 min por IP (igual que `limiter` en server.js)
limiter = Limiter(key_func=get_remote_address, default_limits=["200/15minutes"])

# Límite reforzado para autenticación: 10 req / 15 min por IP
# (igual que `authLimiter` en server.js, aplicado solo a /api/auth/login y /api/auth/registro)
AUTH_RATE_LIMIT = "10/15minutes"
