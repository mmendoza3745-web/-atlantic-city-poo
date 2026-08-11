from fastapi import APIRouter
from controllers.publico_controller import PublicoController

router = APIRouter()


@router.get("/stats")
async def stats():
    return PublicoController.stats()
