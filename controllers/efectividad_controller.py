from fastapi import Request, HTTPException
import models.efectividad_promo as EfectividadPromo


class EfectividadController:

    @staticmethod
    def todas(request: Request):
        try:
            return EfectividadPromo.efectividad_todas()
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def resumen_global(request: Request):
        try:
            return EfectividadPromo.resumen_global()
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def por_promocion(id_promocion: int):
        try:
            data = EfectividadPromo.efectividad_por_id(id_promocion)
            if not data:
                raise HTTPException(status_code=404, detail="Promoción no encontrada.")
            return data
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def historial_sugerencias(id_promocion: int, limite: int = 50):
        try:
            return EfectividadPromo.historial_sugerencias(id_promocion, limite)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# Compatibilidad con imports existentes
def todas(request):
    return EfectividadController.todas(request)

def resumen_global(request):
    return EfectividadController.resumen_global(request)

def por_promocion(id_promocion):
    return EfectividadController.por_promocion(id_promocion)

def historial_sugerencias(id_promocion, limite=50):
    return EfectividadController.historial_sugerencias(id_promocion, limite)
