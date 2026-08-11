from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
import models.reclamo as Reclamo


class ReclamoController:

    @staticmethod
    def crear(request: Request, body: dict):
        id_cliente  = request.state.usuario.get("id_cliente")
        motivo      = body.get("motivo", "").strip()
        descripcion = body.get("descripcion", "").strip()

        if not motivo or not descripcion:
            raise HTTPException(status_code=400, detail="Motivo y descripción son obligatorios.")
        try:
            result = Reclamo.crear(id_cliente, motivo, descripcion)
            return JSONResponse(status_code=201,
                                content={"id": result["id"], "codigo": result["codigo"],
                                         "mensaje": "Reclamo registrado correctamente."})
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def mis_reclamos(request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        try:
            return Reclamo.mis_reclamos(id_cliente)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def listar_empleado(request: Request):
        estado    = request.query_params.get("estado")
        prioridad = request.query_params.get("prioridad")
        limite    = request.query_params.get("limite", 50)
        offset    = request.query_params.get("offset", 0)
        try:
            return Reclamo.listar_empleado(estado=estado, prioridad=prioridad,
                                           limite=limite, offset=offset)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def atender(id: int, request: Request, body: dict):
        id_empleado = request.state.usuario.get("id_empleado")
        estado      = body.get("estado")
        respuesta   = body.get("respuesta")
        prioridad   = body.get("prioridad")
        try:
            Reclamo.atender(id, estado=estado, respuesta=respuesta,
                            prioridad=prioridad, id_empleado=id_empleado)
            return {"mensaje": "Reclamo actualizado correctamente."}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# Compatibilidad con imports existentes
def crear(request, body):
    return ReclamoController.crear(request, body)

def mis_reclamos(request):
    return ReclamoController.mis_reclamos(request)

def listar_empleado(request):
    return ReclamoController.listar_empleado(request)

def atender(id, request, body):
    return ReclamoController.atender(id, request, body)
