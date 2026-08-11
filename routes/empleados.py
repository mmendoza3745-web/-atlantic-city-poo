from fastapi import APIRouter, Request
from middleware.auth import verificar_empleado, verificar_admin
from controllers.empleado_controller import EmpleadoController
from controllers.segmentacion_controller import SegmentacionController

router = APIRouter()


@router.get("/dashboard")
async def dashboard(request: Request):
    verificar_empleado(request)
    return EmpleadoController.dashboard()


@router.get("/visitas")
async def visitas(request: Request):
    verificar_empleado(request)
    return EmpleadoController.visitas(request)


@router.get("/trafico-horas")
async def trafico_horas(request: Request):
    verificar_empleado(request)
    return EmpleadoController.trafico_por_hora(request)


@router.get("/reporte-clientes")
async def reporte_clientes(request: Request):
    verificar_empleado(request)
    return EmpleadoController.reporte_clientes(request)


@router.get("/segmentacion")
async def segmentacion(request: Request):
    verificar_empleado(request)
    return SegmentacionController.listar(request)


@router.post("/recalcular-segmentacion")
async def recalcular_segmentacion(request: Request):
    verificar_empleado(request)
    return SegmentacionController.recalcular(request)


@router.get("/reporte-interacciones")
async def reporte_interacciones(request: Request):
    verificar_empleado(request)
    return EmpleadoController.reporte_interacciones(request)


@router.get("/")
async def listar_empleados(request: Request):
    verificar_empleado(request)
    return EmpleadoController.listar_empleados(request)


@router.get("/{id}")
async def obtener_empleado(id: int, request: Request):
    verificar_empleado(request)
    return EmpleadoController.obtener_empleado(id)


@router.put("/{id}/rol")
async def actualizar_rol(id: int, request: Request):
    verificar_admin(request)
    body = await request.json()
    return EmpleadoController.actualizar_rol_permisos(id, body)


@router.put("/{id}/estado")
async def cambiar_estado(id: int, request: Request):
    verificar_admin(request)
    body = await request.json()
    return EmpleadoController.cambiar_estado_empleado(id, body)
