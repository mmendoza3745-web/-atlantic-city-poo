from fastapi import Request, HTTPException

from config.database import get_connection
import models.pago as Pago
import models.cliente as Cliente
import models.movimiento as Movimiento
import models.promocion as Promocion


class PagoController:

    @staticmethod
    def recargar(request: Request, body: dict):
        id_cliente   = request.state.usuario.get("id_cliente")
        monto        = body.get("monto")
        metodo       = body.get("metodo", "tarjeta")
        referencia   = body.get("referencia")
        id_promocion = body.get("id_promocion")

        if not monto or float(monto) <= 0:
            raise HTTPException(status_code=400, detail="Monto inválido.")

        monto = float(monto)
        conn  = get_connection()
        try:
            conn.start_transaction()

            cliente_saldo  = Cliente.obtener_saldo_simple(conn, id_cliente)
            saldo_anterior = float(cliente_saldo["saldo"])
            bono_deposito  = 0.0
            promo_aplicada = None

            if id_promocion:
                promo_aplicada = Promocion.obtener_promo_aplicable(conn, id_cliente, id_promocion)
                if not promo_aplicada:
                    raise HTTPException(status_code=400, detail="Promoción no válida o agotada.")
                if promo_aplicada["tipo"] != "deposito_duplicado":
                    raise HTTPException(status_code=400, detail="Esta promoción no se puede usar al recargar.")

                min_apuesta = float(promo_aplicada.get("min_apuesta") or 0)
                if monto < min_apuesta:
                    raise HTTPException(status_code=400,
                                        detail=f"El depósito mínimo para esta promoción es S/ {min_apuesta}")

                porcentaje_bono = float(promo_aplicada["valor"])
                max_beneficio   = float(promo_aplicada["max_beneficio"] or 0)
                bono_deposito   = round(min(monto * porcentaje_bono, max_beneficio), 2)

            saldo_nuevo = saldo_anterior + monto + bono_deposito
            Cliente.actualizar_saldo(conn, id_cliente, saldo_nuevo)
            id_pago = Pago.crear_recarga(conn, id_cliente, metodo, monto, referencia)

            Movimiento.registrar(conn, id_cliente=id_cliente, tipo="recarga",
                                 detalle=f"Recarga vía {metodo}", monto=monto,
                                 saldo_anterior=saldo_anterior,
                                 saldo_resultante=saldo_anterior + monto, id_pago=id_pago)

            if bono_deposito > 0:
                Movimiento.registrar(conn, id_cliente=id_cliente, tipo="bono",
                                     detalle=f"Bono por promoción '{promo_aplicada['nombre']}'",
                                     monto=bono_deposito,
                                     saldo_anterior=saldo_anterior + monto,
                                     saldo_resultante=saldo_nuevo, id_pago=id_pago)
                Promocion.registrar_uso(conn, promo_aplicada["id"])

            conn.commit()
            return {
                "mensaje":         "Recarga exitosa.",
                "saldo_actual":    saldo_nuevo,
                "id_pago":         id_pago,
                "bono_aplicado":   bono_deposito,
                "promocion_usada": {"nombre": promo_aplicada["nombre"], "tipo": promo_aplicada["tipo"]} if promo_aplicada else None,
            }
        except HTTPException:
            conn.rollback()
            raise
        except Exception as e:
            conn.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            conn.close()

    @staticmethod
    def retirar(request: Request, body: dict):
        id_cliente = request.state.usuario.get("id_cliente")
        monto      = body.get("monto")
        metodo     = body.get("metodo", "transferencia")

        if not monto or float(monto) <= 0:
            raise HTTPException(status_code=400, detail="Monto inválido.")

        monto = float(monto)
        conn  = get_connection()
        try:
            conn.start_transaction()

            valor_config   = Pago.obtener_configuracion(conn, "minimo_retiro")
            minimo         = float(valor_config) if valor_config is not None else 50.0
            if monto < minimo:
                raise HTTPException(status_code=400, detail=f"Monto mínimo de retiro: S/ {minimo}")

            cliente_saldo  = Cliente.obtener_saldo_simple(conn, id_cliente)
            saldo_anterior = float(cliente_saldo["saldo"])
            if saldo_anterior < monto:
                raise HTTPException(status_code=400, detail="Saldo insuficiente.")

            saldo_nuevo = saldo_anterior - monto
            Cliente.actualizar_saldo(conn, id_cliente, saldo_nuevo)
            id_pago = Pago.crear_retiro(conn, id_cliente, metodo, monto)

            Movimiento.registrar(conn, id_cliente=id_cliente, tipo="retiro",
                                 detalle=f"Solicitud de retiro vía {metodo}", monto=-monto,
                                 saldo_anterior=saldo_anterior, saldo_resultante=saldo_nuevo,
                                 id_pago=id_pago)

            conn.commit()
            return {
                "mensaje":      "Solicitud de retiro registrada. Será procesada en 24-48h.",
                "saldo_actual": saldo_nuevo,
                "id_pago":      id_pago,
            }
        except HTTPException:
            conn.rollback()
            raise
        except Exception as e:
            conn.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        finally:
            conn.close()

    @staticmethod
    def listar(request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        try:
            return Pago.listar_por_cliente(id_cliente)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def listar_pendientes(request: Request):
        estado = request.query_params.get("estado")
        try:
            return Pago.listar_pendientes(estado=estado)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def procesar(id: int, request: Request, body: dict):
        id_empleado = request.state.usuario.get("id_empleado")
        estado      = body.get("estado")
        try:
            Pago.procesar(id, estado, id_empleado)
            return {"mensaje": "Pago procesado correctamente."}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# Compatibilidad con imports existentes
def recargar(request, body):
    return PagoController.recargar(request, body)

def retirar(request, body):
    return PagoController.retirar(request, body)

def listar(request):
    return PagoController.listar(request)

def listar_pendientes(request):
    return PagoController.listar_pendientes(request)

def procesar(id, request, body):
    return PagoController.procesar(id, request, body)
