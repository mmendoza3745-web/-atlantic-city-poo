from fastapi import APIRouter, Request
from middleware.auth import verificar_cliente
from controllers.apuesta_controller import ApuestaController

router = APIRouter()


@router.post("/")
async def crear(request: Request):
    verificar_cliente(request)
    body = await request.json()
    return ApuestaController.crear(request, body)


@router.get("/historial")
async def historial(request: Request):
    verificar_cliente(request)
    return ApuestaController.historial(request)
