from config.database import execute


class PromocionModel:

    # ── Consultas ────────────────────────────────────────────────────────────

    @staticmethod
    def listar_activas(id_cliente: int):
        rows, _ = execute(
            """SELECT cp.id, cp.usos_disponibles, cp.usos_realizados, cp.fecha_asignacion,
                      p.id as id_promocion, p.nombre, p.descripcion, p.tipo, p.valor,
                      p.min_apuesta, p.max_beneficio,
                      CASE
                        WHEN p.fecha_fin < NOW() THEN 'expirada'
                        WHEN cp.usos_disponibles <= 0 THEN 'usada'
                        ELSE 'activa'
                      END as estado_real
               FROM cliente_promociones cp
               JOIN promociones p ON cp.id_promocion = p.id
               WHERE cp.id_cliente = %s AND cp.estado IN ('activa', 'usada')
               ORDER BY p.fecha_fin ASC""",
            (id_cliente,)
        )
        return rows

    @staticmethod
    def listar_todas():
        rows, _ = execute(
            """SELECT p.*, COUNT(cp.id) as veces_asignada,
               (SELECT COUNT(*) FROM cliente_promociones WHERE id_promocion = p.id AND estado = 'activa') as activas_actual
               FROM promociones p
               LEFT JOIN cliente_promociones cp ON p.id = cp.id_promocion
               GROUP BY p.id ORDER BY p.fecha_creacion DESC"""
        )
        return rows

    @staticmethod
    def crear(nombre, descripcion, tipo, valor, min_apuesta, max_beneficio,
              fecha_inicio, fecha_fin, usos_maximos, tier_objetivo, creado_por) -> int:
        _, lastrowid = execute(
            """INSERT INTO promociones (nombre, descripcion, tipo, valor, min_apuesta, max_beneficio,
                                         fecha_inicio, fecha_fin, usos_maximos, tier_objetivo, creado_por)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (nombre, descripcion, tipo, valor, min_apuesta, max_beneficio,
             fecha_inicio, fecha_fin, usos_maximos, tier_objetivo, creado_por)
        )
        return lastrowid

    @staticmethod
    def obtener_por_id(id_promocion: int):
        rows, _ = execute("SELECT * FROM promociones WHERE id = %s", (id_promocion,))
        return rows[0] if rows else None

    @staticmethod
    def actualizar(id_promocion: int, nombre=None, descripcion=None, tipo=None, valor=None,
                   min_apuesta=None, max_beneficio=None, fecha_inicio=None, fecha_fin=None,
                   usos_maximos=None, tier_objetivo=None, estado=None):
        execute(
            """UPDATE promociones SET
                 nombre        = COALESCE(%s, nombre),
                 descripcion   = COALESCE(%s, descripcion),
                 tipo          = COALESCE(%s, tipo),
                 valor         = COALESCE(%s, valor),
                 min_apuesta   = COALESCE(%s, min_apuesta),
                 max_beneficio = COALESCE(%s, max_beneficio),
                 fecha_inicio  = COALESCE(%s, fecha_inicio),
                 fecha_fin     = COALESCE(%s, fecha_fin),
                 usos_maximos  = COALESCE(%s, usos_maximos),
                 tier_objetivo = COALESCE(%s, tier_objetivo),
                 estado        = COALESCE(%s, estado)
               WHERE id = %s""",
            (nombre, descripcion, tipo, valor, min_apuesta, max_beneficio,
             fecha_inicio, fecha_fin, usos_maximos, tier_objetivo, estado, id_promocion)
        )

    @staticmethod
    def tiene_usos_registrados(id_promocion: int) -> bool:
        rows, _ = execute(
            "SELECT 1 FROM cliente_promociones WHERE id_promocion = %s AND usos_realizados > 0 LIMIT 1",
            (id_promocion,)
        )
        return len(rows) > 0

    @staticmethod
    def eliminar(id_promocion: int):
        execute("DELETE FROM promociones WHERE id = %s", (id_promocion,))

    @staticmethod
    def asignar(id_cliente: int, id_promocion: int):
        execute(
            """INSERT INTO cliente_promociones (id_cliente, id_promocion, usos_disponibles)
               VALUES (%s, %s, (SELECT usos_maximos FROM promociones WHERE id = %s))""",
            (id_cliente, id_promocion, id_promocion)
        )

    @staticmethod
    def datos_cliente_para_sugerencias(id_cliente: int):
        rows, _ = execute("SELECT tier, xp_total FROM clientes WHERE id = %s", (id_cliente,))
        return rows[0] if rows else None

    @staticmethod
    def comportamiento_cliente(id_cliente: int):
        rows, _ = execute(
            """SELECT DATEDIFF(NOW(), MAX(fecha_apuesta)) as dias_inactivo,
                      COUNT(*) as total_apuestas,
                      SUM(CASE WHEN resultado = 'perdida' THEN 1 ELSE 0 END) as apuestas_perdidas
               FROM apuestas WHERE id_cliente = %s""",
            (id_cliente,)
        )
        return rows[0] if rows else {}

    @staticmethod
    def candidatas_para_cliente(tier: str, xp_total: int, id_cliente: int):
        rows, _ = execute(
            """SELECT p.* FROM promociones p
               WHERE p.tier_objetivo = %s AND p.estado = 'activa'
               AND p.fecha_inicio <= NOW() AND p.fecha_fin >= NOW()
               AND p.requisito_xp <= %s
               AND p.id NOT IN (
                 SELECT id_promocion FROM cliente_promociones WHERE id_cliente = %s
               )""",
            (tier, xp_total, id_cliente)
        )
        return rows

    # ── Métodos transaccionales ──────────────────────────────────────────────

    @staticmethod
    def obtener_promo_aplicable(conn, id_cliente: int, id_promocion: int):
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """SELECT cp.*, p.tipo, p.valor, p.nombre, p.max_beneficio, p.min_apuesta
               FROM cliente_promociones cp
               JOIN promociones p ON cp.id_promocion = p.id
               WHERE cp.id_cliente = %s AND cp.id_promocion = %s
                 AND cp.estado = 'activa' AND cp.usos_disponibles > 0
                 AND p.estado = 'activa'""",
            (id_cliente, id_promocion)
        )
        row = cursor.fetchone()
        cursor.close()
        return row

    @staticmethod
    def registrar_uso(conn, id_cliente_promocion: int):
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE cliente_promociones
               SET usos_realizados = usos_realizados + 1,
                   usos_disponibles = GREATEST(usos_disponibles - 1, 0),
                   fecha_uso_ultimo = NOW(),
                   estado = CASE WHEN usos_disponibles <= 1 THEN 'usada' ELSE 'activa' END
               WHERE id = %s""",
            (id_cliente_promocion,)
        )
        cursor.close()


# Compatibilidad con imports existentes
def listar_activas(id_cliente):
    return PromocionModel.listar_activas(id_cliente)

def listar_todas():
    return PromocionModel.listar_todas()

def crear(nombre, descripcion, tipo, valor, min_apuesta, max_beneficio,
          fecha_inicio, fecha_fin, usos_maximos, tier_objetivo, creado_por):
    return PromocionModel.crear(nombre, descripcion, tipo, valor, min_apuesta, max_beneficio,
                                 fecha_inicio, fecha_fin, usos_maximos, tier_objetivo, creado_por)

def obtener_por_id(id_promocion):
    return PromocionModel.obtener_por_id(id_promocion)

def actualizar(id_promocion, **kwargs):
    return PromocionModel.actualizar(id_promocion, **kwargs)

def tiene_usos_registrados(id_promocion):
    return PromocionModel.tiene_usos_registrados(id_promocion)

def eliminar(id_promocion):
    return PromocionModel.eliminar(id_promocion)

def asignar(id_cliente, id_promocion):
    return PromocionModel.asignar(id_cliente, id_promocion)

def datos_cliente_para_sugerencias(id_cliente):
    return PromocionModel.datos_cliente_para_sugerencias(id_cliente)

def comportamiento_cliente(id_cliente):
    return PromocionModel.comportamiento_cliente(id_cliente)

def candidatas_para_cliente(tier, xp_total, id_cliente):
    return PromocionModel.candidatas_para_cliente(tier, xp_total, id_cliente)

def obtener_promo_aplicable(conn, id_cliente, id_promocion):
    return PromocionModel.obtener_promo_aplicable(conn, id_cliente, id_promocion)

def registrar_uso(conn, id_cliente_promocion):
    return PromocionModel.registrar_uso(conn, id_cliente_promocion)
