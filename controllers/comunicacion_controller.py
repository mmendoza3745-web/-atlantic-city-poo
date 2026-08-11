from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
import models.comunicacion as Comunicacion
import models.cliente as Cliente


class ComunicacionController:

    @staticmethod
    def crear(request: Request, body: dict):
        correo_cliente           = body.get("correo_cliente", "").strip()
        tipo                     = body.get("tipo", "").strip()
        canal                    = body.get("canal", "sistema")
        asunto                   = body.get("asunto", "").strip()
        mensaje                  = body.get("mensaje", "").strip()
        id_promocion_relacionada = body.get("id_promocion_relacionada")

        if not correo_cliente or not tipo or not asunto or not mensaje:
            raise HTTPException(status_code=400,
                                detail="correo_cliente, tipo, asunto y mensaje son obligatorios.")

        cliente = Cliente.obtener_por_correo(correo_cliente)
        if not cliente:
            raise HTTPException(status_code=404, detail="No se encontró ningún cliente con ese correo.")

        try:
            new_id = Comunicacion.crear(cliente["id"], tipo, canal, asunto,
                                        mensaje, id_promocion_relacionada)
            return JSONResponse(status_code=201,
                                content={"id": new_id, "mensaje": "Comunicación registrada."})
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def mis_comunicaciones(request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        tipo       = request.query_params.get("tipo")
        limite     = request.query_params.get("limite", 50)
        try:
            return Comunicacion.mis_comunicaciones(id_cliente, tipo=tipo, limite=limite)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def por_cliente(correo: str):
        cliente = Cliente.obtener_por_correo(correo)
        if not cliente:
            raise HTTPException(status_code=404, detail="No se encontró ningún cliente con ese correo.")
        try:
            return Comunicacion.por_cliente(cliente["id"])
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def marcar_leida(id: int, request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        try:
            Comunicacion.marcar_leida(id, id_cliente)
            return {"mensaje": "Comunicación marcada como leída."}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# Compatibilidad con imports existentes
def crear(request, body):
    return ComunicacionController.crear(request, body)

def mis_comunicaciones(request):
    return ComunicacionController.mis_comunicaciones(request)

def por_cliente(correo):
    return ComunicacionController.por_cliente(correo)

def marcar_leida(id, request):
    return ComunicacionController.marcar_leida(id, request)
