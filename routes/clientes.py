from fastapi import APIRouter, Request
from middleware.auth import verificar_cliente, verificar_empleado, verificar_admin
from controllers.cliente_controller import ClienteController
from controllers.segmentacion_controller import SegmentacionController

router = APIRouter()


@router.get("/mis-datos")
async def mis_datos(request: Request):
    verificar_cliente(request)
    return ClienteController.mis_datos(request)


@router.put("/actualizar")
async def actualizar(request: Request):
    verificar_cliente(request)
    body = await request.json()
    return ClienteController.actualizar(request, body)


@router.put("/correo")
async def actualizar_correo(request: Request):
    verificar_cliente(request)
    body = await request.json()
    return ClienteController.actualizar_correo(request, body)


@router.delete("/mi-cuenta")
async def eliminar_mi_cuenta(request: Request):
    verificar_cliente(request)
    body = await request.json()
    return ClienteController.eliminar_mi_cuenta(request, body)


@router.get("/estadisticas")
async def estadisticas(request: Request):
    verificar_cliente(request)
    return ClienteController.estadisticas(request)


@router.get("/mis-visitas")
async def mis_visitas(request: Request):
    verificar_cliente(request)
    return ClienteController.mis_visitas(request)


@router.get("/")
async def listar(request: Request):
    verificar_empleado(request)
    return ClienteController.listar(request)


@router.post("/")
async def registrar(request: Request):
    verificar_empleado(request)
    body = await request.json()
    return ClienteController.registrar_por_empleado(request, body)


@router.get("/{id}")
async def obtener(id: int, request: Request):
    verificar_empleado(request)
    return ClienteController.obtener(id)


@router.put("/{id}")
async def actualizar_por_empleado(id: int, request: Request):
    verificar_empleado(request)
    body = await request.json()
    return ClienteController.actualizar_por_empleado(id, body)


@router.delete("/{id}")
async def eliminar(id: int, request: Request):
    verificar_admin(request)
    return ClienteController.eliminar(id)


@router.get("/{id}/historial-segmento")
async def historial_segmento(id: int, request: Request):
    verificar_empleado(request)
    return SegmentacionController.historial_cliente(id)


@router.put("/{id}/segmento")
async def ajustar_segmento(id: int, request: Request):
    verificar_empleado(request)
    body = await request.json()
    return SegmentacionController.ajuste_manual(id, request, body)
