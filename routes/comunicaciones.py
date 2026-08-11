from fastapi import APIRouter, Request
from middleware.auth import verificar_cliente, verificar_empleado
from controllers.comunicacion_controller import ComunicacionController

router = APIRouter()


@router.get("/mis-comunicaciones")
async def mis_comunicaciones(request: Request):
    verificar_cliente(request)
    return ComunicacionController.mis_comunicaciones(request)


@router.put("/{id}/leida")
async def marcar_leida(id: int, request: Request):
    verificar_cliente(request)
    return ComunicacionController.marcar_leida(id, request)


@router.post("/")
async def crear(request: Request):
    verificar_empleado(request)
    body = await request.json()
    return ComunicacionController.crear(request, body)


@router.get("/cliente/{correo}")
async def por_cliente(correo: str, request: Request):
    verificar_empleado(request)
    return ComunicacionController.por_cliente(correo)
