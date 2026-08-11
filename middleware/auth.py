import jwt
import os
from fastapi import Request, HTTPException
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET", "atlantic_city_secret_key_2026_mirnes")
JWT_ALGORITHM = "HS256"


def _extraer_token(request: Request) -> str | None:
    auth_header = request.headers.get("authorization", "")
    parts = auth_header.split(" ")
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    return None


def verificar_token(request: Request) -> dict:
    """
    Verifica el JWT del header Authorization: Bearer <token>.
    Adjunta el payload decodificado a request.state.usuario.
    Lanza 401 si falta el token, 403 si es inválido/expirado.
    """
    token = _extraer_token(request)
    if not token:
        raise HTTPException(status_code=401, detail="Acceso denegado. Token no proporcionado.")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        request.state.usuario = payload
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=403, detail="Token inválido o expirado.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=403, detail="Token inválido o expirado.")


def verificar_cliente(request: Request) -> dict:
    """Requiere token válido + tipo_usuario == 'cliente'."""
    usuario = verificar_token(request)
    if usuario.get("tipo_usuario") != "cliente":
        raise HTTPException(status_code=403, detail="Acceso restringido a clientes.")
    return usuario


def verificar_empleado(request: Request) -> dict:
    """Requiere token válido + tipo_usuario en ['empleado', 'admin']."""
    usuario = verificar_token(request)
    if usuario.get("tipo_usuario") not in ("empleado", "admin"):
        raise HTTPException(status_code=403, detail="Acceso restringido a empleados.")
    return usuario


def verificar_admin(request: Request) -> dict:
    """Requiere token válido + tipo_usuario == 'admin'."""
    usuario = verificar_token(request)
    if usuario.get("tipo_usuario") != "admin":
        raise HTTPException(status_code=403, detail="Acceso restringido a administradores.")
    return usuario
