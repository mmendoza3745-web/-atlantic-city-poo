from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
import models.juego as Juego


class JuegoController:

    @staticmethod
    def listar(request: Request):
        categoria = request.query_params.get("categoria")
        estado    = request.query_params.get("estado", "activo")
        try:
            return Juego.listar(categoria=categoria, estado=estado)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def obtener(id: int):
        juego = Juego.obtener_por_id(id)
        if not juego:
            raise HTTPException(status_code=404, detail="Juego no encontrado.")
        return juego

    @staticmethod
    def crear(body: dict):
        try:
            new_id = Juego.crear(
                nombre      = body.get("nombre"),
                categoria   = body.get("categoria"),
                descripcion = body.get("descripcion"),
                min_apuesta = body.get("min_apuesta"),
                max_apuesta = body.get("max_apuesta"),
                win_rate    = body.get("win_rate"),
                volatilidad = body.get("volatilidad"),
            )
            return JSONResponse(status_code=201, content={"id": new_id, "mensaje": "Juego creado."})
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# Compatibilidad con imports existentes
def listar(request):
    return JuegoController.listar(request)

def obtener(id):
    return JuegoController.obtener(id)

def crear(body):
    return JuegoController.crear(body)
