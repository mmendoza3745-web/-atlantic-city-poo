from fastapi import APIRouter, Request
from middleware.auth import verificar_cliente, verificar_empleado
from controllers.pago_controller import PagoController

router = APIRouter()


@router.post("/recargar")
async def recargar(request: Request):
    verificar_cliente(request)
    body = await request.json()
    return PagoController.recargar(request, body)


@router.post("/retirar")
async def retirar(request: Request):
    verificar_cliente(request)
    body = await request.json()
    return PagoController.retirar(request, body)


@router.get("/pendientes")
async def listar_pendientes(request: Request):
    verificar_empleado(request)
    return PagoController.listar_pendientes(request)


@router.get("/")
async def listar(request: Request):
    verificar_cliente(request)
    return PagoController.listar(request)


@router.put("/{id}/procesar")
async def procesar(id: int, request: Request):
    verificar_empleado(request)
    body = await request.json()
    return PagoController.procesar(id, request, body)
