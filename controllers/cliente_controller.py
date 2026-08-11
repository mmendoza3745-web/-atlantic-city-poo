import re
import bcrypt
from fastapi import Request, HTTPException

from config.database import get_connection
import models.cliente as Cliente
import models.usuario as Usuario


class ClienteController:

    @staticmethod
    def registrar_por_empleado(request: Request, body: dict):
        """
        Alta de un cliente hecha por un empleado desde el módulo Clientes
        (distinto del auto-registro público en POST /api/auth/registro).
        Reutiliza la misma validación y lógica de creación que AuthController.registro,
        pero exige sesión de empleado y no genera token de acceso para el nuevo cliente.
        """
        correo           = body.get("correo", "").strip()
        contrasena       = body.get("contrasena", "")
        nombre           = body.get("nombre", "").strip()
        apellido         = body.get("apellido", "").strip()
        telefono         = body.get("telefono")
        direccion        = body.get("direccion")
        fecha_nacimiento = body.get("fecha_nacimiento")
        dni              = body.get("dni")

        if not correo or not contrasena or not nombre or not apellido:
            raise HTTPException(status_code=400, detail="Correo, contraseña, nombre y apellido son obligatorios.")
        if not re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", correo):
            raise HTTPException(status_code=400, detail="Formato de correo inválido.")
        if not fecha_nacimiento:
            raise HTTPException(status_code=400, detail="La fecha de nacimiento es obligatoria.")
        if not dni:
            raise HTTPException(status_code=400, detail="El DNI es obligatorio para validar la identidad del cliente.")

        conn = get_connection()
        try:
            conn.start_transaction()

            if Usuario.existe_por_correo(conn, correo):
                conn.rollback()
                raise HTTPException(status_code=409, detail="El correo ya está registrado.")

            hash_pw    = bcrypt.hashpw(contrasena.encode(), bcrypt.gensalt(10)).decode()
            id_usuario = Usuario.crear(conn, correo, hash_pw, "cliente")

            valor_config  = Usuario.obtener_configuracion(conn, "saldo_inicial_demo")
            saldo_inicial = float(valor_config) if valor_config is not None else 1000.00
            id_cliente    = Cliente.crear(conn, id_usuario, nombre, apellido, telefono,
                                           direccion, fecha_nacimiento, dni, saldo_inicial)
            Cliente.asignar_promociones_bienvenida(conn, id_cliente)

            conn.commit()
            return {
                "mensaje": "Cliente registrado exitosamente.",
                "id_usuario": id_usuario,
                "id_cliente": id_cliente,
            }
        except HTTPException:
            conn.rollback()
            raise
        except Exception as e:
            conn.rollback()
            print(f"Error registro de cliente por empleado: {e}")
            raise HTTPException(status_code=500, detail="Error en el servidor al registrar el cliente.")
        finally:
            conn.close()

    @staticmethod
    def listar(request: Request):
        tier     = request.query_params.get("tier")
        busqueda = request.query_params.get("busqueda")
        limite   = request.query_params.get("limite", 50)
        offset   = request.query_params.get("offset", 0)
        return Cliente.listar(tier=tier, busqueda=busqueda, limite=limite, offset=offset)

    @staticmethod
    def obtener(id: int):
        cliente = Cliente.obtener_por_id(id)
        if not cliente:
            raise HTTPException(status_code=404, detail="Cliente no encontrado.")
        return cliente

    @staticmethod
    def mis_datos(request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        cliente    = Cliente.mis_datos(id_cliente)
        if not cliente:
            raise HTTPException(status_code=404, detail="Cliente no encontrado.")
        return cliente

    @staticmethod
    def actualizar(request: Request, body: dict):
        id_cliente = request.state.usuario.get("id_cliente")
        Cliente.actualizar(
            id_cliente,
            telefono                   = body.get("telefono"),
            direccion                  = body.get("direccion"),
            preferencias_juego         = body.get("preferencias_juego"),
            preferencias_promocionales = body.get("preferencias_promocionales"),
        )
        return {"mensaje": "Perfil actualizado correctamente."}

    @staticmethod
    def estadisticas(request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        return Cliente.estadisticas(id_cliente)

    @staticmethod
    def mis_visitas(request: Request):
        id_usuario = request.state.usuario.get("id")
        limite     = request.query_params.get("limite", 50)
        return Cliente.mis_visitas(id_usuario, limite)

    @staticmethod
    def eliminar(id: int):
        """
        'Eliminar' cliente = baja lógica (soft delete), no borrado físico.
        Se desactiva el usuario (estado = 'suspendido') para conservar el
        historial de apuestas, pagos y reclamos, igual que el patrón usado
        para desactivar empleados (EmpleadoController.cambiar_estado_empleado).
        """
        cliente = Cliente.obtener_por_id(id)
        if not cliente:
            raise HTTPException(status_code=404, detail="Cliente no encontrado.")
        if cliente.get("estado") == "suspendido":
            raise HTTPException(status_code=409, detail="El cliente ya está desactivado.")

        Usuario.actualizar_estado(cliente["id_usuario"], "suspendido")
        return {"mensaje": "Cliente desactivado correctamente."}

    @staticmethod
    def actualizar_por_empleado(id: int, body: dict):
        if not Cliente.existe_por_id(id):
            raise HTTPException(status_code=404, detail="Cliente no encontrado.")
        Cliente.actualizar_por_empleado(
            id,
            telefono  = body.get("telefono"),
            direccion = body.get("direccion"),
            tier      = body.get("tier"),
            notas     = body.get("notas"),
        )
        return {"mensaje": "Perfil de cliente actualizado correctamente."}

    @staticmethod
    def actualizar_correo(request: Request, body: dict):
        correo_nuevo = body.get("correo_nuevo", "").strip()
        contrasena   = body.get("contrasena", "")

        if not correo_nuevo or not contrasena:
            raise HTTPException(status_code=400, detail="Correo nuevo y contraseña son obligatorios.")

        if not re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", correo_nuevo):
            raise HTTPException(status_code=400, detail="Formato de correo inválido.")

        id_usuario = request.state.usuario.get("id")
        conn       = get_connection()
        try:
            conn.start_transaction()

            if Usuario.existe_por_correo(conn, correo_nuevo):
                conn.rollback()
                raise HTTPException(status_code=409, detail="Ese correo ya está registrado por otro usuario.")

            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT contrasena_hash FROM usuarios WHERE id = %s", (id_usuario,))
            row = cursor.fetchone()
            cursor.close()

            if not row:
                conn.rollback()
                raise HTTPException(status_code=404, detail="Usuario no encontrado.")

            if not bcrypt.checkpw(contrasena.encode(), row["contrasena_hash"].encode()):
                conn.rollback()
                raise HTTPException(status_code=401, detail="Contraseña incorrecta.")

            Usuario.actualizar_correo(id_usuario, correo_nuevo)
            conn.commit()
            return {"mensaje": "Correo actualizado correctamente.", "correo_nuevo": correo_nuevo}
        except HTTPException:
            conn.rollback()
            raise
        except Exception as e:
            conn.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            conn.close()

    @staticmethod
    def eliminar_mi_cuenta(request: Request, body: dict):
        """
        El propio cliente elimina (desactiva) su cuenta desde 'Mi Perfil'.
        Por seguridad exige confirmar la contraseña actual, igual que el
        cambio de correo. Es una baja lógica (soft delete): se pone el
        usuario en estado 'suspendido' para conservar historial de apuestas,
        pagos y reclamos — mismo patrón que ClienteController.eliminar (admin).
        """
        contrasena = body.get("contrasena", "")
        if not contrasena:
            raise HTTPException(status_code=400, detail="Debés confirmar tu contraseña para eliminar la cuenta.")

        id_usuario = request.state.usuario.get("id")
        id_cliente = request.state.usuario.get("id_cliente")

        conn = get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT contrasena_hash, estado FROM usuarios WHERE id = %s", (id_usuario,))
            row = cursor.fetchone()
            cursor.close()

            if not row:
                raise HTTPException(status_code=404, detail="Usuario no encontrado.")

            if not bcrypt.checkpw(contrasena.encode(), row["contrasena_hash"].encode()):
                raise HTTPException(status_code=401, detail="Contraseña incorrecta.")

            if row.get("estado") == "suspendido":
                raise HTTPException(status_code=409, detail="Tu cuenta ya está desactivada.")

            Usuario.actualizar_estado(id_usuario, "suspendido")
            return {"mensaje": "Tu cuenta fue eliminada correctamente. ¡Gracias por haber jugado con nosotros!"}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            conn.close()


# Compatibilidad con imports existentes
def registrar_por_empleado(request, body):
    return ClienteController.registrar_por_empleado(request, body)

def listar(request):
    return ClienteController.listar(request)

def obtener(id):
    return ClienteController.obtener(id)

def eliminar(id):
    return ClienteController.eliminar(id)

def mis_datos(request):
    return ClienteController.mis_datos(request)

def actualizar(request, body):
    return ClienteController.actualizar(request, body)

def estadisticas(request):
    return ClienteController.estadisticas(request)

def mis_visitas(request):
    return ClienteController.mis_visitas(request)

def actualizar_por_empleado(id, body):
    return ClienteController.actualizar_por_empleado(id, body)

def actualizar_correo(request, body):
    return ClienteController.actualizar_correo(request, body)

def eliminar_mi_cuenta(request, body):
    return ClienteController.eliminar_mi_cuenta(request, body)
