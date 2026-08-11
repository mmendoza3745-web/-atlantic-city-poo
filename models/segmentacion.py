from config.database import execute, get_connection


class SegmentacionModel:

    # ── Lógica de negocio ────────────────────────────────────────────────────

    @staticmethod
    def calcular_frecuencia(total_visitas: int) -> str:
        if total_visitas >= 20:
            return "Frecuente"
        if total_visitas >= 5:
            return "Regular"
        return "Ocasional"

    @staticmethod
    def calcular_gasto(gasto_acumulado: float) -> str:
        if gasto_acumulado >= 5000:
            return "Alto gasto"
        if gasto_acumulado >= 1000:
            return "Gasto medio"
        return "Bajo gasto"

    # ── Recálculo masivo ─────────────────────────────────────────────────────

    @staticmethod
    def recalcular_todos() -> int:
        rows, _ = execute(
            """SELECT c.id AS id_cliente,
                      COUNT(DISTINCT v.id) AS total_visitas,
                      COALESCE(SUM(a.monto), 0) AS gasto_acumulado
               FROM clientes c
               JOIN usuarios u ON c.id_usuario = u.id
               LEFT JOIN visitas v ON v.id_usuario = u.id
               LEFT JOIN apuestas a ON a.id_cliente = c.id
               GROUP BY c.id"""
        )
        if not rows:
            return 0

        conn = get_connection()
        try:
            conn.start_transaction()
            cursor = conn.cursor()
            for r in rows:
                frec  = SegmentacionModel.calcular_frecuencia(int(r["total_visitas"]))
                gasto = SegmentacionModel.calcular_gasto(float(r["gasto_acumulado"]))
                cursor.execute(
                    """INSERT INTO cliente_segmentacion
                           (id_cliente, total_visitas, gasto_acumulado,
                            segmento_frecuencia, segmento_gasto,
                            ajustado_manual, ajustado_por, motivo_ajuste)
                       VALUES (%s, %s, %s, %s, %s, FALSE, NULL, NULL)""",
                    (r["id_cliente"], r["total_visitas"], r["gasto_acumulado"], frec, gasto)
                )
            cursor.close()
            conn.commit()
            return len(rows)
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # ── Ajuste manual ─────────────────────────────────────────────────────────

    @staticmethod
    def ajuste_manual(id_cliente: int, segmento_frecuencia: str,
                      segmento_gasto: str, id_empleado: int, motivo: str = None):
        rows, _ = execute(
            """SELECT COUNT(DISTINCT v.id) AS total_visitas,
                      COALESCE(SUM(a.monto), 0) AS gasto_acumulado
               FROM clientes c
               JOIN usuarios u ON c.id_usuario = u.id
               LEFT JOIN visitas  v ON v.id_usuario = u.id
               LEFT JOIN apuestas a ON a.id_cliente = c.id
               WHERE c.id = %s""",
            (id_cliente,)
        )
        metricas = rows[0] if rows else {"total_visitas": 0, "gasto_acumulado": 0}
        execute(
            """INSERT INTO cliente_segmentacion
                   (id_cliente, total_visitas, gasto_acumulado,
                    segmento_frecuencia, segmento_gasto,
                    ajustado_manual, ajustado_por, motivo_ajuste)
               VALUES (%s, %s, %s, %s, %s, TRUE, %s, %s)""",
            (id_cliente, metricas["total_visitas"], metricas["gasto_acumulado"],
             segmento_frecuencia, segmento_gasto, id_empleado, motivo or None)
        )

    # ── Consultas ────────────────────────────────────────────────────────────

    @staticmethod
    def listar_actual(frecuencia=None, gasto=None):
        query = "SELECT * FROM v_segmentacion_actual WHERE 1=1"
        params = []
        if frecuencia:
            query += " AND segmento_frecuencia = %s"
            params.append(frecuencia)
        if gasto:
            query += " AND segmento_gasto = %s"
            params.append(gasto)
        query += " ORDER BY gasto_acumulado DESC"
        rows, _ = execute(query, tuple(params))
        return rows

    @staticmethod
    def historial_cliente(id_cliente: int):
        rows, _ = execute(
            """SELECT cs.*, CONCAT(e.nombre, ' ', e.apellido) AS ajustado_por_nombre
               FROM cliente_segmentacion cs
               LEFT JOIN empleados e ON cs.ajustado_por = e.id
               WHERE cs.id_cliente = %s
               ORDER BY cs.fecha_calculo DESC""",
            (id_cliente,)
        )
        return rows

    @staticmethod
    def tiene_datos() -> bool:
        rows, _ = execute("SELECT 1 FROM cliente_segmentacion LIMIT 1")
        return len(rows) > 0


# Compatibilidad con imports existentes
def recalcular_todos():
    return SegmentacionModel.recalcular_todos()

def ajuste_manual(id_cliente, segmento_frecuencia, segmento_gasto, id_empleado, motivo=None):
    return SegmentacionModel.ajuste_manual(id_cliente, segmento_frecuencia, segmento_gasto, id_empleado, motivo)

def listar_actual(frecuencia=None, gasto=None):
    return SegmentacionModel.listar_actual(frecuencia, gasto)

def historial_cliente(id_cliente):
    return SegmentacionModel.historial_cliente(id_cliente)

def tiene_datos():
    return SegmentacionModel.tiene_datos()
