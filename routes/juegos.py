from fastapi import APIRouter, Request
from middleware.auth import verificar_token, verificar_empleado
from controllers.juego_controller import JuegoController

router = APIRouter()


@router.get("/")
async def listar(request: Request):
    verificar_token(request)
    return JuegoController.listar(request)


@router.post("/")
async def crear(request: Request):
    verificar_empleado(request)
    body = await request.json()
    return JuegoController.crear(body)


@router.get("/{id}")
async def obtener(id: int, request: Request):
    verificar_token(request)
    return JuegoController.obtener(id)
