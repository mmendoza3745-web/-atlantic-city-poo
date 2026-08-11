from fastapi import APIRouter, Request
from middleware.auth import verificar_token
from middleware.rate_limit import limiter, AUTH_RATE_LIMIT
from controllers.auth_controller import AuthController

router = APIRouter()


@router.post("/registro")
@limiter.limit(AUTH_RATE_LIMIT)
async def registro(request: Request):
    body = await request.json()
    return AuthController.registro(body)


@router.post("/login")
@limiter.limit(AUTH_RATE_LIMIT)
async def login(request: Request):
    body = await request.json()
    return AuthController.login(body, request)


@router.get("/perfil")
async def perfil(request: Request):
    verificar_token(request)
    return AuthController.perfil(request)
