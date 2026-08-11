from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
import models.promocion as Promocion
import models.cliente as Cliente
import models.efectividad_promo as EfectividadPromo


class PromocionController:

    @staticmethod
    def listar_activas(request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        try:
            return Promocion.listar_activas(id_cliente)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def listar_todas():
        try:
            return Promocion.listar_todas()
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def crear(request: Request, body: dict):
        try:
            new_id = Promocion.crear(
                nombre        = body.get("nombre"),
                descripcion   = body.get("descripcion"),
                tipo          = body.get("tipo"),
                valor         = body.get("valor"),
                min_apuesta   = body.get("min_apuesta"),
                max_beneficio = body.get("max_beneficio"),
                fecha_inicio  = body.get("fecha_inicio"),
                fecha_fin     = body.get("fecha_fin"),
                usos_maximos  = body.get("usos_maximos"),
                tier_objetivo = body.get("tier_objetivo"),
                creado_por    = request.state.usuario.get("id"),
            )
            return JSONResponse(status_code=201, content={"id": new_id, "mensaje": "Promoción creada."})
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def editar(id: int, body: dict):
        try:
            if not Promocion.obtener_por_id(id):
                raise HTTPException(status_code=404, detail="Promoción no encontrada.")
            Promocion.actualizar(id, **{k: body.get(k) for k in
                ["nombre", "descripcion", "tipo", "valor", "min_apuesta", "max_beneficio",
                 "fecha_inicio", "fecha_fin", "usos_maximos", "tier_objetivo", "estado"]})
            return {"mensaje": "Promoción actualizada."}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def eliminar(id: int):
        try:
            if not Promocion.obtener_por_id(id):
                raise HTTPException(status_code=404, detail="Promoción no encontrada.")
            if Promocion.tiene_usos_registrados(id):
                raise HTTPException(status_code=400,
                                    detail="No se puede eliminar: ya tiene usos registrados.")
            Promocion.eliminar(id)
            return {"mensaje": "Promoción eliminada."}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def asignar(body: dict):
        id_promocion   = body.get("id_promocion")
        correo_cliente = body.get("correo_cliente")
        id_cliente     = body.get("id_cliente")

        if not id_promocion:
            raise HTTPException(status_code=400, detail="Debe indicar la promoción a asignar.")

        id_cliente_final = id_cliente
        if not id_cliente_final and correo_cliente:
            cliente = Cliente.obtener_por_correo(correo_cliente.strip())
            if not cliente:
                raise HTTPException(status_code=404, detail="No existe un cliente con ese correo.")
            id_cliente_final = cliente["id"]

        if not id_cliente_final:
            raise HTTPException(status_code=400, detail="Debe indicar el cliente (correo o id).")

        try:
            Promocion.asignar(id_cliente_final, id_promocion)
            return {"mensaje": "Promoción asignada correctamente."}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    def sugerencias(request: Request):
        id_cliente = request.state.usuario.get("id_cliente")
        try:
            cliente = Promocion.datos_cliente_para_sugerencias(id_cliente)
            if not cliente:
                raise HTTPException(status_code=404, detail="Cliente no encontrado.")

            comp             = Promocion.comportamiento_cliente(id_cliente)
            dias_inactivo    = comp.get("dias_inactivo") if comp.get("dias_inactivo") is not None else 999
            total_apuestas   = comp.get("total_apuestas") or 0
            apuestas_perdidas = comp.get("apuestas_perdidas") or 0
            tasa_perdida     = (apuestas_perdidas / total_apuestas) if total_apuestas > 0 else 0

            candidatas = Promocion.candidatas_para_cliente(
                cliente["tier"], cliente["xp_total"], id_cliente
            )

            sugerencias_list = []
            for promo in candidatas:
                puntaje = 0
                motivo  = "Disponible para tu nivel"
                if dias_inactivo >= 14 and promo.get("tipo") in ("apuesta_gratis", "deposito_duplicado"):
                    puntaje += 30
                    motivo   = "Te extrañamos, vuelve con este beneficio"
                if tasa_perdida >= 0.5 and promo.get("tipo") == "cashback":
                    puntaje += 25
                    motivo   = "Recupera parte de tus apuestas recientes"
                if total_apuestas >= 20 and promo.get("tipo") == "torneo":
                    puntaje += 20
                    motivo   = "Eres un jugador activo, participa en el torneo"
                puntaje += min(float(promo.get("valor") or 0), 10)
                sugerencias_list.append({**promo, "puntaje": puntaje, "motivo_sugerido": motivo})

            sugerencias_list.sort(key=lambda x: x["puntaje"], reverse=True)
            resultado = sugerencias_list[:5]

            try:
                EfectividadPromo.registrar_sugerencias(id_cliente, resultado)
            except Exception as log_err:
                print(f"[WARN] No se pudo registrar sugerencias en log: {log_err}")

            return resultado
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# Compatibilidad con imports existentes
def listar_activas(request):
    return PromocionController.listar_activas(request)

def listar_todas():
    return PromocionController.listar_todas()

def crear(request, body):
    return PromocionController.crear(request, body)

def editar(id, body):
    return PromocionController.editar(id, body)

def eliminar(id):
    return PromocionController.eliminar(id)

def asignar(body):
    return PromocionController.asignar(body)

def sugerencias(request):
    return PromocionController.sugerencias(request)
