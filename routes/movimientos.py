from fastapi import APIRouter, Request
from middleware.auth import verificar_cliente
from controllers.movimiento_controller import MovimientoController

router = APIRouter()


@router.get("/resumen")
async def resumen(request: Request):
    verificar_cliente(request)
    return MovimientoController.resumen(request)


@router.get("/")
async def historial(request: Request):
    verificar_cliente(request)
    return MovimientoController.historial(request)
