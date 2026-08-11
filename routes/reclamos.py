from fastapi import APIRouter, Request
from middleware.auth import verificar_cliente, verificar_empleado
from controllers.reclamo_controller import ReclamoController

router = APIRouter()


@router.post("/")
async def crear(request: Request):
    verificar_cliente(request)
    body = await request.json()
    return ReclamoController.crear(request, body)


@router.get("/mis-reclamos")
async def mis_reclamos(request: Request):
    verificar_cliente(request)
    return ReclamoController.mis_reclamos(request)


@router.get("/")
async def listar_empleado(request: Request):
    verificar_empleado(request)
    return ReclamoController.listar_empleado(request)


@router.put("/{id}/atender")
async def atender(id: int, request: Request):
    verificar_empleado(request)
    body = await request.json()
    return ReclamoController.atender(id, request, body)
