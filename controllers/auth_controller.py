from datetime import datetime, timezone, timedelta
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
import jwt
import bcrypt
from ua_parser import user_agent_parser

from config.database import get_connection, execute
from middleware.auth import JWT_SECRET, JWT_ALGORITHM
import models.usuario as Usuario
import models.cliente as Cliente
import models.empleado as Empleado


class AuthController:

    @staticmethod
    def registro(body: dict):
        correo           = body.get("correo", "").strip()
        contrasena       = body.get("contrasena", "")
        nombre           = body.get("nombre", "").strip()
        apellido         = body.get("apellido", "").strip()
        telefono         = body.get("telefono")
        direccion        = body.get("direccion")
        fecha_nacimiento = body.get("fecha_nacimiento")
        dni              = body.get("dni")
        tipo             = body.get("tipo", "cliente")

        if not correo or not contrasena or not nombre or not apellido:
            raise HTTPException(status_code=400, detail="Correo, contraseña, nombre y apellido son obligatorios.")

        if tipo == "cliente":
            if not fecha_nacimiento:
                raise HTTPException(status_code=400, detail="La fecha de nacimiento es obligatoria para registrarse.")
            try:
                nacimiento = datetime.strptime(fecha_nacimiento, "%Y-%m-%d")
            except ValueError:
                raise HTTPException(status_code=400, detail="Fecha de nacimiento inválida.")

            hoy  = datetime.now()
            edad = hoy.year - nacimiento.year
            if (hoy.month, hoy.day) < (nacimiento.month, nacimiento.day):
                edad -= 1
            if edad < 18:
                raise HTTPException(status_code=403, detail="Debes ser mayor de 18 años para registrarte.")
            if not dni:
                raise HTTPException(status_code=400, detail="El DNI es obligatorio para validar tu identidad.")

        conn = get_connection()
        try:
            conn.start_transaction()

            if Usuario.existe_por_correo(conn, correo):
                conn.rollback()
                raise HTTPException(status_code=409, detail="El correo ya está registrado.")

            hash_pw    = bcrypt.hashpw(contrasena.encode(), bcrypt.gensalt(10)).decode()
            id_usuario = Usuario.crear(conn, correo, hash_pw, tipo)

            if tipo == "cliente":
                valor_config  = Usuario.obtener_configuracion(conn, "saldo_inicial_demo")
                saldo_inicial = float(valor_config) if valor_config is not None else 1000.00
                id_cliente    = Cliente.crear(conn, id_usuario, nombre, apellido, telefono,
                                               direccion, fecha_nacimiento, dni, saldo_inicial)
                Cliente.asignar_promociones_bienvenida(conn, id_cliente)
            else:
                Empleado.crear(conn, id_usuario, nombre, apellido, telefono)

            conn.commit()
            return JSONResponse(
                status_code=201,
                content={"mensaje": "Usuario registrado exitosamente.", "id_usuario": id_usuario}
            )
        except HTTPException:
            conn.rollback()
            raise
        except Exception as e:
            conn.rollback()
            print(f"Error registro: {e}")
            raise HTTPException(status_code=500, detail="Error en el servidor al registrar usuario.")
        finally:
            conn.close()

    @staticmethod
    def login(body: dict, request: Request):
        correo    = body.get("correo", "")
        contrasena = body.get("contrasena", "")

        if not correo or not contrasena:
            raise HTTPException(status_code=400, detail="Correo y contraseña son obligatorios.")

        usuario = Usuario.buscar_para_login(correo)
        if not usuario:
            raise HTTPException(status_code=401, detail="Credenciales inválidas o usuario inactivo.")

        hash_stored = usuario.get("contrasena_hash", "")
        if not bcrypt.checkpw(contrasena.encode(), hash_stored.encode()):
            raise HTTPException(status_code=401, detail="Credenciales inválidas.")

        Usuario.actualizar_ultimo_acceso(usuario["id"])

        payload = {
            "id":           usuario["id"],
            "correo":       usuario["correo"],
            "tipo_usuario": usuario["tipo_usuario"],
            "id_cliente":   usuario.get("id_cliente"),
            "id_empleado":  usuario.get("id_empleado"),
            "nombre":       usuario.get("nombre") or usuario["correo"],
            "tier":         usuario.get("tier"),
            "exp":          datetime.now(timezone.utc) + timedelta(hours=24),
        }
        token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

        try:
            forwarded        = request.headers.get("x-forwarded-for")
            ip               = forwarded if forwarded else (request.client.host if request.client else "unknown")
            user_agent_str   = request.headers.get("user-agent", "")
            parsed           = user_agent_parser.Parse(user_agent_str)
            dispositivo      = parsed["device"]["family"] or "desktop"
            navegador        = parsed["user_agent"]["family"] or None
            sistema_operativo = parsed["os"]["family"] or None

            execute(
                """INSERT INTO visitas (id_usuario, tipo_usuario, ip_address, user_agent, dispositivo,
                                         navegador, sistema_operativo, pagina_ultima, token_sesion)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, '/api/auth/login', %s)""",
                (usuario["id"], usuario["tipo_usuario"], ip, user_agent_str,
                 dispositivo, navegador, sistema_operativo, token)
            )
        except Exception as ve:
            print(f"[login] No se pudo registrar la visita: {ve}")

        return {
            "token": token,
            "usuario": {
                "id":           usuario["id"],
                "correo":       usuario["correo"],
                "tipo_usuario": usuario["tipo_usuario"],
                "nombre":       usuario.get("nombre"),
                "apellido":     usuario.get("apellido"),
                "tier":         usuario.get("tier"),
                "saldo":        usuario.get("saldo"),
                "xp_total":     usuario.get("xp_total"),
                "cargo":        usuario.get("cargo"),
                "departamento": usuario.get("departamento"),
            }
        }

    @staticmethod
    def perfil(request: Request):
        u    = request.state.usuario
        tipo = u.get("tipo_usuario")
        p    = Usuario.perfil_cliente(u["id"]) if tipo == "cliente" else Usuario.perfil_empleado(u["id"])
        if not p:
            raise HTTPException(status_code=404, detail="Usuario no encontrado.")
        return {"perfil": p}


# Compatibilidad con imports existentes
ctrl = AuthController()

def registro(body):
    return AuthController.registro(body)

def login(body, request):
    return AuthController.login(body, request)

def perfil(request):
    return AuthController.perfil(request)
