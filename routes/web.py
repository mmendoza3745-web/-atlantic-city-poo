from fastapi import APIRouter
from controllers.web_controller import WebController

router = APIRouter()


@router.get("/")
async def index():
    return WebController.index()


@router.get("/empleado")
async def empleado():
    return WebController.empleado()
