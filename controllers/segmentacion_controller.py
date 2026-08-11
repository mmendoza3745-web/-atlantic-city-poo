from fastapi import Request, HTTPException
import models.segmentacion as Segmentacion
import models.cliente as Cliente


class SegmentacionController:

    @staticmethod
    def recalcular(request: Request):
        try:
            total = Segmentacion.recalcular_todos()
            return {"mensaje": f"Segmentación recalculada para {total} clientes.", "total": total}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def listar(request: Request):
        frecuencia = request.query_params.get("frecuencia")
        gasto      = request.query_params.get("gasto")
        try:
            if not Segmentacion.tiene_datos():
                import models.empleado as Empleado
                return Empleado.segmentacion(frecuencia=frecuencia, gasto=gasto)
            return Segmentacion.listar_actual(frecuencia=frecuencia, gasto=gasto)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def historial_cliente(id_cliente: int):
        try:
            if not Cliente.existe_por_id(id_cliente):
                raise HTTPException(status_code=404, detail="Cliente no encontrado.")
            return Segmentacion.historial_cliente(id_cliente)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def ajuste_manual(id_cliente: int, request: Request, body: dict):
        FRECUENCIAS_VALIDAS = {"Frecuente", "Regular", "Ocasional"}
        GASTOS_VALIDOS      = {"Alto gasto", "Gasto medio", "Bajo gasto"}

        frecuencia = body.get("segmento_frecuencia")
        gasto      = body.get("segmento_gasto")
        motivo     = body.get("motivo", "").strip() or None

        if frecuencia not in FRECUENCIAS_VALIDAS:
            raise HTTPException(status_code=400,
                                detail=f"segmento_frecuencia inválido. Opciones: {FRECUENCIAS_VALIDAS}")
        if gasto not in GASTOS_VALIDOS:
            raise HTTPException(status_code=400,
                                detail=f"segmento_gasto inválido. Opciones: {GASTOS_VALIDOS}")
        if not Cliente.existe_por_id(id_cliente):
            raise HTTPException(status_code=404, detail="Cliente no encontrado.")

        id_empleado = request.state.usuario.get("id_empleado") or request.state.usuario.get("id")

        try:
            Segmentacion.ajuste_manual(
                id_cliente=id_cliente, segmento_frecuencia=frecuencia,
                segmento_gasto=gasto, id_empleado=id_empleado, motivo=motivo,
            )
            return {"mensaje": "Segmento ajustado manualmente."}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# Compatibilidad con imports existentes
def recalcular(request):
    return SegmentacionController.recalcular(request)

def listar(request):
    return SegmentacionController.listar(request)

def historial_cliente(id_cliente):
    return SegmentacionController.historial_cliente(id_cliente)

def ajuste_manual(id_cliente, request, body):
    return SegmentacionController.ajuste_manual(id_cliente, request, body)
