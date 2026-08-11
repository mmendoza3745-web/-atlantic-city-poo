from fastapi import Request, HTTPException
import models.movimiento as Movimiento


class MovimientoController:

    @staticmethod
    def historial(request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        tipo   = request.query_params.get("tipo")
        desde  = request.query_params.get("desde")
        hasta  = request.query_params.get("hasta")
        limite = request.query_params.get("limite")
        offset = request.query_params.get("offset")
        try:
            return Movimiento.historial(id_cliente, tipo=tipo, desde=desde,
                                        hasta=hasta, limite=limite, offset=offset)
        except Exception as e:
            print(f"Error historial movimientos: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def resumen(request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        try:
            return Movimiento.resumen(id_cliente)
        except Exception as e:
            print(f"Error resumen movimientos: {e}")
            raise HTTPException(status_code=500, detail=str(e))


# Compatibilidad con imports existentes
def historial(request):
    return MovimientoController.historial(request)

def resumen(request):
    return MovimientoController.resumen(request)
