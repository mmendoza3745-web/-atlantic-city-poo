from fastapi import Request, HTTPException

from config.database import get_connection
import models.empleado as Empleado
import models.usuario as Usuario


class EmpleadoController:

    @staticmethod
    def dashboard():
        try:
            return Empleado.dashboard()
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def trafico_por_hora(request: Request):
        desde = request.query_params.get("desde")
        hasta = request.query_params.get("hasta")
        tipo  = request.query_params.get("tipo")
        try:
            return Empleado.trafico_por_hora(desde=desde, hasta=hasta, tipo=tipo)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def visitas(request: Request):
        desde  = request.query_params.get("desde")
        hasta  = request.query_params.get("hasta")
        tipo   = request.query_params.get("tipo")
        limite = request.query_params.get("limite", 100)
        try:
            return Empleado.visitas(desde=desde, hasta=hasta, tipo=tipo, limite=limite)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def reporte_clientes(request: Request):
        tier  = request.query_params.get("tier")
        desde = request.query_params.get("desde")
        hasta = request.query_params.get("hasta")
        try:
            return Empleado.reporte_clientes(tier=tier, desde=desde, hasta=hasta)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def listar_empleados(request: Request):
        activo = request.query_params.get("activo")
        cargo  = request.query_params.get("cargo")
        try:
            return Empleado.listar(activo=activo, cargo=cargo)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def obtener_empleado(id: int):
        empleado = Empleado.obtener_por_id(id)
        if not empleado:
            raise HTTPException(status_code=404, detail="Empleado no encontrado.")
        return empleado

    @staticmethod
    def actualizar_rol_permisos(id: int, body: dict):
        cargo        = body.get("cargo")
        departamento = body.get("departamento")
        permisos     = body.get("permisos")
        tipo_usuario = body.get("tipo_usuario")

        conn = get_connection()
        try:
            conn.start_transaction()
            empleado = Empleado.buscar_id_usuario(conn, id)
            if not empleado:
                conn.rollback()
                raise HTTPException(status_code=404, detail="Empleado no encontrado.")

            Empleado.actualizar_rol_permisos(conn, id, cargo=cargo,
                                              departamento=departamento, permisos=permisos)

            if tipo_usuario and tipo_usuario in ("empleado", "admin"):
                Usuario.actualizar_tipo_usuario(conn, empleado["id_usuario"], tipo_usuario)

            conn.commit()
            return {"mensaje": "Rol y permisos actualizados correctamente."}
        except HTTPException:
            conn.rollback()
            raise
        except Exception as e:
            conn.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            conn.close()

    @staticmethod
    def cambiar_estado_empleado(id: int, body: dict):
        activo = body.get("activo")
        try:
            conn     = get_connection()
            empleado = Empleado.buscar_id_usuario(conn, id)
            conn.close()
            if not empleado:
                raise HTTPException(status_code=404, detail="Empleado no encontrado.")
            Empleado.cambiar_estado(id, activo)
            Usuario.actualizar_estado(empleado["id_usuario"], "activo" if activo else "suspendido")
            return {"mensaje": f"Empleado {'activado' if activo else 'desactivado'} correctamente."}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def segmentacion(request: Request):
        from controllers.segmentacion_controller import listar as seg_listar
        return seg_listar(request)

    @staticmethod
    def reporte_interacciones(request: Request):
        tipos_validos = ["apuesta", "pago", "reclamo", "comunicacion"]
        tipo   = request.query_params.get("tipo")
        tier   = request.query_params.get("tier")
        desde  = request.query_params.get("desde")
        hasta  = request.query_params.get("hasta")
        limite = request.query_params.get("limite", 100)

        if tipo and tipo not in tipos_validos:
            raise HTTPException(status_code=400, detail="Tipo de interacción inválido.")
        try:
            return Empleado.reporte_interacciones(tipo=tipo, tier=tier,
                                                   desde=desde, hasta=hasta, limite=limite)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# Compatibilidad con imports existentes
def dashboard():
    return EmpleadoController.dashboard()

def trafico_por_hora(request):
    return EmpleadoController.trafico_por_hora(request)

def visitas(request):
    return EmpleadoController.visitas(request)

def reporte_clientes(request):
    return EmpleadoController.reporte_clientes(request)

def listar_empleados(request):
    return EmpleadoController.listar_empleados(request)

def obtener_empleado(id):
    return EmpleadoController.obtener_empleado(id)

def actualizar_rol_permisos(id, body):
    return EmpleadoController.actualizar_rol_permisos(id, body)

def cambiar_estado_empleado(id, body):
    return EmpleadoController.cambiar_estado_empleado(id, body)

def segmentacion(request):
    return EmpleadoController.segmentacion(request)

def reporte_interacciones(request):
    return EmpleadoController.reporte_interacciones(request)
