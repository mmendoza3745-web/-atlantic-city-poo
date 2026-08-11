import jwt
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from config.database import get_connection
from middleware.auth import JWT_SECRET, JWT_ALGORITHM


def _actualizar_visita_sync(ruta: str, token: str, decoded: dict):
    """
    Actualiza la visita en BD de forma síncrona.
    Se llama desde un thread executor para no bloquear el event loop.
    Equivalente exacto al pool.execute() de Express tras next().
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Actualiza la última página vista en la sesión activa
        # (la fila se creó en el login — no insertamos nueva)
        cursor.execute(
            "UPDATE visitas SET pagina_ultima = %s, fecha_salida = NOW() WHERE token_sesion = %s",
            (ruta, token)
        )

        # Actualiza la última actividad del cliente
        if decoded.get("tipo_usuario") == "cliente" and decoded.get("id_cliente"):
            cursor.execute(
                "UPDATE clientes SET ultima_actividad = NOW() WHERE id = %s",
                (decoded["id_cliente"],)
            )

        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"[registrarVisita] No se pudo actualizar la visita: {e}")


class RegistrarVisitaMiddleware(BaseHTTPMiddleware):
    """
    Equivalente al middleware registrarVisita de Express.

    Diferencia de orden respecto al JS:
      Express:  registrar visita → next() (antes de la respuesta)
      FastAPI:  call_next() → registrar visita (después de la respuesta)

    El comportamiento observable es idéntico: la fila de visitas se
    actualiza en cada petición autenticada, y los errores de BD no
    afectan la respuesta al cliente.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        # 1. Procesar la request y obtener la response del handler
        response = await call_next(request)

        ruta = request.url.path.split("?")[0]

        # Solo aplica a rutas /api/* — igual que Express
        if not ruta.startswith("/api/"):
            return response

        # No actualizar en login/registro (la fila se crea ahí)
        if ruta in ("/api/auth/login", "/api/auth/registro"):
            return response

        # Extraer token del header Authorization: Bearer <token>
        auth_header = request.headers.get("authorization", "")
        parts = auth_header.split(" ")
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return response

        token = parts[1]
        try:
            decoded = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        except Exception:
            # Token inválido — la response 401/403 ya fue enviada por los guards
            return response

        # 2. Actualizar visita después de enviar la response (no bloqueante)
        import asyncio
        loop = asyncio.get_event_loop()
        loop.run_in_executor(None, _actualizar_visita_sync, ruta, token, decoded)

        return response
