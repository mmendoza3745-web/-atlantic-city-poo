from config.database import execute


class EfectividadPromoModel:

    @staticmethod
    def registrar_sugerencias(id_cliente: int, sugerencias: list):
        if not sugerencias:
            return
        for s in sugerencias:
            execute(
                """INSERT INTO promocion_sugerencias_log (id_cliente, id_promocion, puntaje, motivo)
                   VALUES (%s, %s, %s, %s)""",
                (
                    id_cliente,
                    s.get("id_promocion") or s.get("id"),
                    s.get("puntaje", 0),
                    s.get("motivo_sugerido", ""),
                )
            )

    @staticmethod
    def efectividad_todas():
        rows, _ = execute(
            "SELECT * FROM v_efectividad_promociones ORDER BY tasa_uso_pct DESC, total_asignaciones DESC"
        )
        return rows

    @staticmethod
    def efectividad_por_id(id_promocion: int):
        rows, _ = execute(
            "SELECT * FROM v_efectividad_promociones WHERE id = %s",
            (id_promocion,)
        )
        return rows[0] if rows else None

    @staticmethod
    def historial_sugerencias(id_promocion: int, limite: int = 50):
        rows, _ = execute(
            """SELECT sl.fecha_sugerida, sl.puntaje, sl.motivo,
                      CONCAT(c.nombre, ' ', c.apellido) AS cliente_nombre,
                      c.tier, cp.usos_realizados, cp.fecha_uso_ultimo
               FROM promocion_sugerencias_log sl
               JOIN clientes c ON sl.id_cliente = c.id
               LEFT JOIN cliente_promociones cp
                      ON cp.id_cliente = sl.id_cliente AND cp.id_promocion = sl.id_promocion
               WHERE sl.id_promocion = %s
               ORDER BY sl.fecha_sugerida DESC
               LIMIT %s""",
            (id_promocion, limite)
        )
        return rows

    @staticmethod
    def resumen_global():
        rows, _ = execute(
            """SELECT ROUND(AVG(tasa_uso_pct), 2) AS avg_tasa_uso,
                      SUM(total_sugeridas) AS total_sugeridas,
                      SUM(sugerencias_convertidas) AS total_convertidas,
                      ROUND(AVG(tasa_conversion_pct), 2) AS avg_tasa_conversion
               FROM v_efectividad_promociones
               WHERE estado = 'activa'"""
        )
        return rows[0] if rows else {}


# Compatibilidad con imports existentes
def registrar_sugerencias(id_cliente, sugerencias):
    return EfectividadPromoModel.registrar_sugerencias(id_cliente, sugerencias)

def efectividad_todas():
    return EfectividadPromoModel.efectividad_todas()

def efectividad_por_id(id_promocion):
    return EfectividadPromoModel.efectividad_por_id(id_promocion)

def historial_sugerencias(id_promocion, limite=50):
    return EfectividadPromoModel.historial_sugerencias(id_promocion, limite)

def resumen_global():
    return EfectividadPromoModel.resumen_global()
