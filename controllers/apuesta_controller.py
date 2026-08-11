from fastapi import Request, HTTPException

from config.database import get_connection
import models.apuesta as Apuesta
import models.juego as Juego
import models.cliente as Cliente
import models.promocion as Promocion
import models.movimiento as Movimiento
import models.torneo as Torneo

TIPOS_PROMO_APUESTA = {"apuesta_gratis", "bono_porcentaje", "tiradas_gratis", "cashback", "torneo"}


class ApuestaController:

    @staticmethod
    def crear(request: Request, body: dict):
        id_cliente   = request.state.usuario.get("id_cliente")
        id_juego     = body.get("id_juego")
        monto        = body.get("monto")
        id_promocion = body.get("id_promocion")

        if id_promocion is not None:
            try:
                id_promocion = int(id_promocion)
            except (ValueError, TypeError):
                id_promocion = None

        if not id_juego or not monto or float(monto) <= 0:
            raise HTTPException(status_code=400, detail="Juego y monto válido son obligatorios.")

        monto = float(monto)
        conn  = get_connection()
        try:
            conn.start_transaction()

            juego = Juego.obtener_activo_para_apostar(conn, id_juego)
            if not juego:
                raise HTTPException(status_code=404, detail="Juego no disponible.")

            if monto < float(juego["min_apuesta"]) or monto > float(juego["max_apuesta"]):
                raise HTTPException(
                    status_code=400,
                    detail=f"Monto debe estar entre S/ {juego['min_apuesta']} y S/ {juego['max_apuesta']}"
                )

            cliente        = Cliente.obtener_saldo_para_actualizar(conn, id_cliente)
            monto_cubierto = 0.0
            promo_aplicada = None
            xp_apuesta     = 10

            if id_promocion:
                promo_aplicada = Promocion.obtener_promo_aplicable(conn, id_cliente, id_promocion)
                print(f"[DEBUG] id_cliente={id_cliente} id_promocion={id_promocion} promo_aplicada={promo_aplicada}")
                if not promo_aplicada:
                    raise HTTPException(status_code=400, detail="Promoción no válida o agotada.")

                tipo_promo = promo_aplicada["tipo"]
                if tipo_promo not in TIPOS_PROMO_APUESTA:
                    raise HTTPException(status_code=400, detail="Esta promoción no se puede usar al apostar.")

                if tipo_promo == "apuesta_gratis":
                    monto_cubierto = min(monto, float(promo_aplicada["valor"]))

                elif tipo_promo == "tiradas_gratis":
                    if juego["categoria"] != "slots":
                        raise HTTPException(status_code=400,
                                            detail="Esta promoción de tiradas gratis solo aplica a slots.")
                    monto_cubierto = min(monto, float(promo_aplicada["valor"]))

                elif tipo_promo == "torneo":
                    xp_apuesta += 5
                    Torneo.registrar_apuesta_torneo(conn, id_promocion, id_cliente, monto)

            monto_real     = monto - monto_cubierto
            saldo_anterior = float(cliente["saldo"])

            if saldo_anterior < monto_real:
                raise HTTPException(status_code=400, detail="Saldo insuficiente.")

            saldo_nuevo = saldo_anterior - monto_real
            info_tier   = Cliente.actualizar_saldo_y_xp(conn, id_cliente, saldo_nuevo, xp_apuesta)

            Movimiento.registrar(
                conn, id_cliente=id_cliente, tipo="apuesta",
                detalle=f"Apuesta en {juego['nombre']}", monto=-monto_real,
                saldo_anterior=saldo_anterior, saldo_resultante=saldo_nuevo,
                id_referencia=id_juego
            )

            id_apuesta = Apuesta.crear(conn, id_cliente, id_juego, monto, monto_cubierto, id_promocion)
            resultado  = Apuesta.calcular_premio(monto, juego["categoria"], float(juego["win_rate"]))

            premio_data = None
            bono_extra  = 0.0
            saldo_final = saldo_nuevo

            if resultado["gano"]:
                premio_total = resultado["premio"]

                if promo_aplicada and promo_aplicada["tipo"] == "bono_porcentaje":
                    bono_extra    = premio_total * float(promo_aplicada["valor"])
                    max_beneficio = float(promo_aplicada["max_beneficio"] or 0)
                    if bono_extra > max_beneficio:
                        bono_extra = max_beneficio
                    premio_total += bono_extra

                saldo_pre_premio = saldo_nuevo
                saldo_final      = saldo_pre_premio + premio_total
                info_tier        = Cliente.actualizar_saldo_y_xp(conn, id_cliente, saldo_final, 50)

                Apuesta.insertar_premio(conn, id_apuesta, id_cliente, premio_total,
                                        resultado["multiplicador"],
                                        f"Premio en {juego['nombre']}", bono_extra, id_promocion)

                Movimiento.registrar(
                    conn, id_cliente=id_cliente, tipo="premio",
                    detalle=f"Premio en {juego['nombre']}", monto=premio_total,
                    saldo_anterior=saldo_pre_premio, saldo_resultante=saldo_final,
                    id_apuesta=id_apuesta
                )

                premio_data = {
                    "monto":         premio_total,
                    "multiplicador": resultado["multiplicador"],
                    "bono_extra":    bono_extra,
                }

            elif promo_aplicada and promo_aplicada["tipo"] == "cashback":
                cashback_pct   = float(promo_aplicada["valor"])
                max_beneficio  = float(promo_aplicada["max_beneficio"] or 0)
                cashback_monto = round(min(monto_real * cashback_pct, max_beneficio), 2)

                if cashback_monto > 0:
                    saldo_con_cashback = saldo_nuevo + cashback_monto
                    Cliente.actualizar_saldo(conn, id_cliente, saldo_con_cashback)
                    Movimiento.registrar(
                        conn, id_cliente=id_cliente, tipo="cashback",
                        detalle=f"Cashback {cashback_pct * 100:.0f}% en {juego['nombre']}",
                        monto=cashback_monto,
                        saldo_anterior=saldo_nuevo, saldo_resultante=saldo_con_cashback,
                        id_apuesta=id_apuesta
                    )
                    saldo_nuevo = saldo_con_cashback

            Apuesta.finalizar(conn, id_apuesta, "ganada" if resultado["gano"] else "perdida")

            if promo_aplicada:
                Promocion.registrar_uso(conn, promo_aplicada["id"])

            conn.commit()

            return {
                "mensaje":         "¡Ganaste!" if resultado["gano"] else "Sin suerte esta vez",
                "apuesta":         {"id": id_apuesta, "monto": monto, "resultado": "ganada" if resultado["gano"] else "perdida"},
                "premio":          premio_data,
                "saldo_actual":    saldo_final if premio_data else saldo_nuevo,
                "promocion_usada": {"nombre": promo_aplicada["nombre"], "tipo": promo_aplicada["tipo"]} if promo_aplicada else None,
                "xp_total":        info_tier["xp_total"],
                "tier_actual":     info_tier["tier_nuevo"],
                "subio_tier":      info_tier["subio_tier"],
            }

        except HTTPException:
            conn.rollback()
            raise
        except Exception as e:
            conn.rollback()
            import traceback
            traceback.print_exc()
            print(f"Error procesando apuesta: {e}")
            raise HTTPException(status_code=500, detail=f"Error procesando apuesta: {str(e)}")
        finally:
            conn.close()

    @staticmethod
    def historial(request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        limite     = request.query_params.get("limite", 50)
        offset     = request.query_params.get("offset", 0)
        return Apuesta.historial(id_cliente, limite, offset)


# Compatibilidad con imports existentes
def crear(request, body):
    return ApuestaController.crear(request, body)

def historial(request):
    return ApuestaController.historial(request)
