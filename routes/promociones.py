from fastapi import APIRouter, Request
from middleware.auth import verificar_cliente, verificar_empleado, verificar_admin
from controllers.promocion_controller import PromocionController
from controllers.efectividad_controller import EfectividadController

router = APIRouter()


@router.get("/mis-promociones")
async def mis_promociones(request: Request):
    verificar_cliente(request)
    return PromocionController.listar_activas(request)


@router.get("/sugerencias")
async def sugerencias(request: Request):
    verificar_cliente(request)
    return PromocionController.sugerencias(request)


@router.get("/efectividad/resumen")
async def efectividad_resumen(request: Request):
    verificar_empleado(request)
    return EfectividadController.resumen_global(request)


@router.get("/efectividad")
async def efectividad_todas(request: Request):
    verificar_empleado(request)
    return EfectividadController.todas(request)


@router.get("/efectividad/{id}")
async def efectividad_por_promo(id: int, request: Request):
    verificar_empleado(request)
    return EfectividadController.por_promocion(id)


@router.get("/efectividad/{id}/sugerencias")
async def sugerencias_log(id: int, request: Request):
    verificar_empleado(request)
    limite = int(request.query_params.get("limite", 50))
    return EfectividadController.historial_sugerencias(id, limite)


@router.get("/")
async def listar_todas(request: Request):
    verificar_empleado(request)
    return PromocionController.listar_todas()


@router.post("/")
async def crear(request: Request):
    verificar_admin(request)
    body = await request.json()
    return PromocionController.crear(request, body)


@router.post("/asignar")
async def asignar(request: Request):
    verificar_empleado(request)
    body = await request.json()
    return PromocionController.asignar(body)


@router.put("/{id}")
async def editar(id: int, request: Request):
    verificar_admin(request)
    body = await request.json()
    return PromocionController.editar(id, body)


@router.delete("/{id}")
async def eliminar(id: int, request: Request):
    verificar_admin(request)
    return PromocionController.eliminar(id)
