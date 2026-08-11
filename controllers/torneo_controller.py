from fastapi import HTTPException
from config.database import get_connection
import models.torneo as Torneo
import models.cliente as Cliente
import models.movimiento as Movimiento


class TorneoController:

    @staticmethod
    def listar_torneos():
        try:
            return Torneo.listar_torneos()
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def obtener_standings(id_promocion: int):
        try:
            torneo = Torneo.obtener_torneo_activo_por_promo(id_promocion)
            if not torneo:
                raise HTTPException(status_code=404, detail="Torneo no encontrado.")
            return {"torneo": torneo, "standings": Torneo.standings(id_promocion)}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def cerrar_torneo(id_promocion: int):
        conn = get_connection()
        try:
            conn.start_transaction()
            ganadores = Torneo.cerrar_y_repartir(conn, id_promocion)

            for g in ganadores:
                id_cliente = g["id_cliente"]
                premio     = g["premio"]
                posicion   = g["posicion"]

                cliente          = Cliente.obtener_saldo_para_actualizar(conn, id_cliente)
                saldo_anterior   = float(cliente["saldo"])
                saldo_resultante = saldo_anterior + premio

                Cliente.actualizar_saldo(conn, id_cliente, saldo_resultante)
                Movimiento.registrar(
                    conn,
                    id_cliente       = id_cliente,
                    tipo             = "premio_torneo",
                    detalle          = f"Premio torneo — posición #{posicion}",
                    monto            = premio,
                    saldo_anterior   = saldo_anterior,
                    saldo_resultante = saldo_resultante,
                    id_referencia    = id_promocion,
                )

            conn.commit()
            return {"mensaje": "Torneo cerrado. Premios acreditados.", "ganadores": ganadores}

        except HTTPException:
            conn.rollback()
            raise
        except ValueError as e:
            conn.rollback()
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            conn.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            conn.close()


# Compatibilidad con imports existentes
def listar_torneos():
    return TorneoController.listar_torneos()

def obtener_standings(id_promocion):
    return TorneoController.obtener_standings(id_promocion)

def cerrar_torneo(id_promocion):
    return TorneoController.cerrar_torneo(id_promocion)
