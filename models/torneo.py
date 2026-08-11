from config.database import execute

PESOS_PODIO = [0.30, 0.20, 0.15, 0.10, 0.08, 0.05, 0.04, 0.03, 0.03, 0.02]


class TorneoModel:

    # ── Consultas ────────────────────────────────────────────────────────────

    @staticmethod
    def standings(id_promocion: int):
        rows, _ = execute(
            """SELECT tp.id, tp.id_cliente,
                      CONCAT(c.nombre, ' ', c.apellido) AS cliente_nombre,
                      c.tier, tp.monto_total_apostado, tp.apuestas_count,
                      tp.fecha_ultima_apuesta,
                      ROW_NUMBER() OVER (
                        ORDER BY tp.monto_total_apostado DESC, tp.fecha_ultima_apuesta ASC
                      ) AS posicion
               FROM torneo_participaciones tp
               JOIN clientes c ON tp.id_cliente = c.id
               WHERE tp.id_promocion = %s
               ORDER BY posicion""",
            (id_promocion,)
        )
        return rows

    @staticmethod
    def obtener_torneo_activo_por_promo(id_promocion: int):
        rows, _ = execute(
            "SELECT id, nombre, max_beneficio, fecha_fin, estado FROM promociones WHERE id = %s AND tipo = 'torneo'",
            (id_promocion,)
        )
        return rows[0] if rows else None

    @staticmethod
    def listar_torneos():
        rows, _ = execute(
            """SELECT p.id, p.nombre, p.descripcion, p.max_beneficio,
                      p.fecha_inicio, p.fecha_fin, p.estado,
                      COUNT(tp.id) AS participantes,
                      COALESCE(SUM(tp.monto_total_apostado), 0) AS monto_total_torneo
               FROM promociones p
               LEFT JOIN torneo_participaciones tp ON tp.id_promocion = p.id
               WHERE p.tipo = 'torneo'
               GROUP BY p.id
               ORDER BY p.fecha_fin DESC"""
        )
        return rows

    # ── Transaccionales ──────────────────────────────────────────────────────

    @staticmethod
    def registrar_apuesta_torneo(conn, id_promocion: int, id_cliente: int, monto: float):
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO torneo_participaciones
                   (id_promocion, id_cliente, monto_total_apostado, apuestas_count, fecha_ultima_apuesta)
               VALUES (%s, %s, %s, 1, NOW())
               ON DUPLICATE KEY UPDATE
                   monto_total_apostado = monto_total_apostado + VALUES(monto_total_apostado),
                   apuestas_count       = apuestas_count + 1,
                   fecha_ultima_apuesta = NOW()""",
            (id_promocion, id_cliente, monto)
        )
        cursor.close()

    @staticmethod
    def cerrar_y_repartir(conn, id_promocion: int) -> list:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, max_beneficio, estado FROM promociones WHERE id = %s AND tipo = 'torneo' FOR UPDATE",
            (id_promocion,)
        )
        promo = cursor.fetchone()
        cursor.close()

        if not promo:
            raise ValueError("Promoción no encontrada o no es de tipo torneo.")
        if promo["estado"] == "expirada":
            raise ValueError("Este torneo ya fue cerrado anteriormente.")

        pozo = float(promo["max_beneficio"])

        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """SELECT tp.id_cliente, tp.monto_total_apostado, tp.apuestas_count,
                      CONCAT(c.nombre, ' ', c.apellido) AS cliente_nombre
               FROM torneo_participaciones tp
               JOIN clientes c ON tp.id_cliente = c.id
               WHERE tp.id_promocion = %s
               ORDER BY tp.monto_total_apostado DESC, tp.fecha_ultima_apuesta ASC
               LIMIT 10""",
            (id_promocion,)
        )
        top10 = cursor.fetchall()
        cursor.close()

        if not top10:
            raise ValueError("No hay participantes en este torneo.")

        ganadores = []
        for i, participante in enumerate(top10):
            pct    = PESOS_PODIO[i]
            premio = round(pozo * pct, 2)
            ganadores.append({
                "posicion":       i + 1,
                "id_cliente":     participante["id_cliente"],
                "nombre":         participante["cliente_nombre"],
                "monto_apostado": float(participante["monto_total_apostado"]),
                "apuestas_count": participante["apuestas_count"],
                "porcentaje":     pct,
                "premio":         premio,
            })

        cursor = conn.cursor()
        cursor.execute("UPDATE promociones SET estado = 'expirada' WHERE id = %s", (id_promocion,))
        cursor.close()

        return ganadores


# Compatibilidad con imports existentes
def standings(id_promocion):
    return TorneoModel.standings(id_promocion)

def obtener_torneo_activo_por_promo(id_promocion):
    return TorneoModel.obtener_torneo_activo_por_promo(id_promocion)

def listar_torneos():
    return TorneoModel.listar_torneos()

def registrar_apuesta_torneo(conn, id_promocion, id_cliente, monto):
    return TorneoModel.registrar_apuesta_torneo(conn, id_promocion, id_cliente, monto)

def cerrar_y_repartir(conn, id_promocion):
    return TorneoModel.cerrar_y_repartir(conn, id_promocion)
