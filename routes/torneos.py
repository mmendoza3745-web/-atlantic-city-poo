from fastapi import APIRouter, Request
from middleware.auth import verificar_empleado
from controllers.torneo_controller import TorneoController

router = APIRouter()


@router.get("/")
async def listar_torneos(request: Request):
    verificar_empleado(request)
    return TorneoController.listar_torneos()


@router.get("/{id}/standings")
async def standings(id: int, request: Request):
    verificar_empleado(request)
    return TorneoController.obtener_standings(id)


@router.post("/{id}/cerrar")
async def cerrar_torneo(id: int, request: Request):
    verificar_empleado(request)
    return TorneoController.cerrar_torneo(id)
