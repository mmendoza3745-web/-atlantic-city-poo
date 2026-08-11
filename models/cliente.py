import json
from config.database import get_connection, execute

TIER_THRESHOLDS = [
    ("Bronze",   0),
    ("Silver",   1000),
    ("Gold",     3000),
    ("Platinum", 7000),
    ("Elite",    15000),
]


class ClienteModel:

    # ── Lógica de negocio ────────────────────────────────────────────────────

    @staticmethod
    def calcular_tier(xp_total: int):
        tier_actual = TIER_THRESHOLDS[0][0]
        siguiente_umbral = None
        for i, (nombre, umbral) in enumerate(TIER_THRESHOLDS):
            if xp_total >= umbral:
                tier_actual = nombre
                siguiente_umbral = TIER_THRESHOLDS[i + 1][1] if i + 1 < len(TIER_THRESHOLDS) else None
            else:
                break
        xp_para_siguiente = (siguiente_umbral - xp_total) if siguiente_umbral is not None else 0
        return tier_actual, xp_para_siguiente

    # ── Consultas ────────────────────────────────────────────────────────────

    @staticmethod
    def listar(tier=None, busqueda=None, limite=50, offset=0):
        query = """
            SELECT c.id, c.nombre, c.apellido, c.telefono, c.tier, c.saldo, c.saldo_bloqueado,
                   c.xp_total, c.notas, c.ultima_actividad,
                   u.correo, u.estado, u.fecha_registro,
                   COUNT(DISTINCT a.id) AS total_apuestas,
                   SUM(CASE WHEN a.resultado = 'ganada' THEN 1 ELSE 0 END) AS apuestas_ganadas,
                   COALESCE(SUM(p.monto_premio), 0) AS total_premios,
                   MAX(a.fecha_apuesta) AS ultima_apuesta,
                   COUNT(DISTINCT r.id) AS total_reclamos
            FROM clientes c
            JOIN usuarios u ON c.id_usuario = u.id
            LEFT JOIN apuestas a ON c.id = a.id_cliente AND a.estado = 'finalizada'
            LEFT JOIN premios p ON a.id = p.id_apuesta
            LEFT JOIN reclamos r ON c.id = r.id_cliente
            WHERE 1=1"""
        params = []
        if tier:
            query += " AND c.tier = %s"
            params.append(tier)
        if busqueda:
            query += " AND (c.nombre LIKE %s OR c.apellido LIKE %s OR u.correo LIKE %s)"
            params.extend([f"%{busqueda}%", f"%{busqueda}%", f"%{busqueda}%"])
        query += """ GROUP BY c.id, c.nombre, c.apellido, c.telefono, c.tier, c.saldo,
                              c.saldo_bloqueado, c.xp_total, c.notas, c.ultima_actividad,
                              u.correo, u.estado, u.fecha_registro"""
        limite_n = int(limite) if str(limite).isdigit() else 50
        offset_n = int(offset) if str(offset).isdigit() else 0
        query += f" ORDER BY c.saldo DESC LIMIT {limite_n} OFFSET {offset_n}"
        rows, _ = execute(query, tuple(params))
        return rows

    @staticmethod
    def obtener_por_correo(correo: str):
        rows, _ = execute(
            "SELECT c.*, u.correo, u.estado FROM clientes c JOIN usuarios u ON c.id_usuario = u.id WHERE u.correo = %s",
            (correo,)
        )
        return rows[0] if rows else None

    @staticmethod
    def obtener_por_id(id: int):
        rows, _ = execute(
            "SELECT c.*, u.correo, u.estado FROM clientes c JOIN usuarios u ON c.id_usuario = u.id WHERE c.id = %s",
            (id,)
        )
        return rows[0] if rows else None

    @staticmethod
    def mis_datos(id_cliente: int):
        rows, _ = execute(
            "SELECT c.*, u.correo FROM clientes c JOIN usuarios u ON c.id_usuario = u.id WHERE c.id = %s",
            (id_cliente,)
        )
        return rows[0] if rows else None

    @staticmethod
    def actualizar(id_cliente: int, telefono=None, direccion=None,
                   preferencias_juego=None, preferencias_promocionales=None):
        execute(
            """UPDATE clientes SET
                 telefono = COALESCE(%s, telefono),
                 direccion = COALESCE(%s, direccion),
                 preferencias_juego = COALESCE(%s, preferencias_juego),
                 preferencias_promocionales = COALESCE(%s, preferencias_promocionales)
               WHERE id = %s""",
            (
                telefono or None,
                direccion or None,
                json.dumps(preferencias_juego) if preferencias_juego else None,
                json.dumps(preferencias_promocionales) if preferencias_promocionales else None,
                id_cliente
            )
        )

    @staticmethod
    def estadisticas(id_cliente: int):
        stats, _ = execute(
            """SELECT COUNT(DISTINCT a.id) as total_apuestas,
                      SUM(CASE WHEN a.resultado = 'ganada' THEN 1 ELSE 0 END) as apuestas_ganadas,
                      SUM(CASE WHEN a.resultado = 'perdida' THEN 1 ELSE 0 END) as apuestas_perdidas,
                      COALESCE(SUM(p.monto_premio), 0) as total_premios,
                      COALESCE(SUM(a.monto), 0) as total_apostado,
                      MAX(a.fecha_apuesta) as ultima_apuesta,
                      COUNT(DISTINCT a.id_juego) as juegos_distintos
               FROM apuestas a
               LEFT JOIN premios p ON a.id = p.id_apuesta
               WHERE a.id_cliente = %s AND a.estado = 'finalizada'""",
            (id_cliente,)
        )
        racha, _ = execute(
            """SELECT multiplicador, j.nombre as juego
               FROM premios pr
               JOIN apuestas a ON pr.id_apuesta = a.id
               JOIN juegos j ON a.id_juego = j.id
               WHERE pr.id_cliente = %s ORDER BY pr.multiplicador DESC LIMIT 1""",
            (id_cliente,)
        )
        return {"estadisticas": stats[0] if stats else {}, "mejor_racha": racha[0] if racha else None}

    @staticmethod
    def mis_visitas(id_usuario: int, limite=50):
        limite_n = int(limite) if str(limite).isdigit() else 50
        rows, _ = execute(
            f"""SELECT fecha_entrada, dispositivo, navegador, sistema_operativo, pagina_ultima
                FROM visitas WHERE id_usuario = %s ORDER BY fecha_entrada DESC LIMIT {limite_n}""",
            (id_usuario,)
        )
        return rows

    @staticmethod
    def existe_por_id(id: int) -> bool:
        rows, _ = execute("SELECT id FROM clientes WHERE id = %s", (id,))
        return len(rows) > 0

    @staticmethod
    def actualizar_por_empleado(id: int, telefono=None, direccion=None, tier=None, notas=None):
        execute(
            """UPDATE clientes SET
                 telefono = COALESCE(%s, telefono),
                 direccion = COALESCE(%s, direccion),
                 tier = COALESCE(%s, tier),
                 notas = COALESCE(%s, notas)
               WHERE id = %s""",
            (telefono or None, direccion or None, tier or None, notas or None, id)
        )

    # ── Métodos transaccionales ──────────────────────────────────────────────

    @staticmethod
    def obtener_saldo_para_actualizar(conn, id_cliente: int):
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT saldo, xp_total FROM clientes WHERE id = %s FOR UPDATE", (id_cliente,))
        row = cursor.fetchone()
        cursor.close()
        return row

    @staticmethod
    def actualizar_saldo_y_xp(conn, id_cliente: int, saldo: float, xp_sumar: int):
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT xp_total, tier FROM clientes WHERE id = %s FOR UPDATE", (id_cliente,))
        row = cursor.fetchone()
        xp_anterior  = row["xp_total"] if row else 0
        tier_anterior = row["tier"]    if row else "Bronze"
        xp_nuevo = xp_anterior + xp_sumar
        tier_nuevo, xp_para_siguiente = ClienteModel.calcular_tier(xp_nuevo)
        cursor.execute(
            """UPDATE clientes
               SET saldo = %s, xp_total = %s, tier = %s, xp_para_siguiente = %s
               WHERE id = %s""",
            (saldo, xp_nuevo, tier_nuevo, xp_para_siguiente, id_cliente)
        )
        cursor.close()
        return {
            "xp_total":      xp_nuevo,
            "tier_anterior": tier_anterior,
            "tier_nuevo":    tier_nuevo,
            "subio_tier":    tier_nuevo != tier_anterior,
        }

    @staticmethod
    def actualizar_saldo(conn, id_cliente: int, saldo: float):
        cursor = conn.cursor()
        cursor.execute("UPDATE clientes SET saldo = %s WHERE id = %s", (saldo, id_cliente))
        cursor.close()

    @staticmethod
    def obtener_saldo_simple(conn, id_cliente: int):
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT saldo FROM clientes WHERE id = %s FOR UPDATE", (id_cliente,))
        row = cursor.fetchone()
        cursor.close()
        return row

    @staticmethod
    def crear(conn, id_usuario: int, nombre: str, apellido: str, telefono=None,
              direccion=None, fecha_nacimiento=None, dni=None, saldo_inicial=0.0) -> int:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO clientes (id_usuario, nombre, apellido, telefono, direccion,
                                     fecha_nacimiento, dni, saldo)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (id_usuario, nombre, apellido, telefono or None,
             direccion or None, fecha_nacimiento or None, dni or None, saldo_inicial)
        )
        new_id = cursor.lastrowid
        cursor.close()
        return new_id

    @staticmethod
    def asignar_promociones_bienvenida(conn, id_cliente: int):
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO cliente_promociones (id_cliente, id_promocion, usos_disponibles)
               SELECT %s, p.id, p.usos_maximos
               FROM promociones p
               WHERE p.tier_objetivo = 'Bronze' AND p.estado = 'activa'
               AND p.fecha_inicio <= NOW() AND p.fecha_fin >= NOW()""",
            (id_cliente,)
        )
        cursor.close()


# Compatibilidad con imports existentes
def calcular_tier(xp_total):
    return ClienteModel.calcular_tier(xp_total)

def listar(tier=None, busqueda=None, limite=50, offset=0):
    return ClienteModel.listar(tier, busqueda, limite, offset)

def obtener_por_correo(correo):
    return ClienteModel.obtener_por_correo(correo)

def obtener_por_id(id):
    return ClienteModel.obtener_por_id(id)

def mis_datos(id_cliente):
    return ClienteModel.mis_datos(id_cliente)

def actualizar(id_cliente, telefono=None, direccion=None, preferencias_juego=None, preferencias_promocionales=None):
    return ClienteModel.actualizar(id_cliente, telefono, direccion, preferencias_juego, preferencias_promocionales)

def estadisticas(id_cliente):
    return ClienteModel.estadisticas(id_cliente)

def mis_visitas(id_usuario, limite=50):
    return ClienteModel.mis_visitas(id_usuario, limite)

def existe_por_id(id):
    return ClienteModel.existe_por_id(id)

def actualizar_por_empleado(id, telefono=None, direccion=None, tier=None, notas=None):
    return ClienteModel.actualizar_por_empleado(id, telefono, direccion, tier, notas)

def obtener_saldo_para_actualizar(conn, id_cliente):
    return ClienteModel.obtener_saldo_para_actualizar(conn, id_cliente)

def actualizar_saldo_y_xp(conn, id_cliente, saldo, xp_sumar):
    return ClienteModel.actualizar_saldo_y_xp(conn, id_cliente, saldo, xp_sumar)

def actualizar_saldo(conn, id_cliente, saldo):
    return ClienteModel.actualizar_saldo(conn, id_cliente, saldo)

def obtener_saldo_simple(conn, id_cliente):
    return ClienteModel.obtener_saldo_simple(conn, id_cliente)

def crear(conn, id_usuario, nombre, apellido, telefono=None, direccion=None,
          fecha_nacimiento=None, dni=None, saldo_inicial=0.0):
    return ClienteModel.crear(conn, id_usuario, nombre, apellido, telefono,
                               direccion, fecha_nacimiento, dni, saldo_inicial)

def asignar_promociones_bienvenida(conn, id_cliente):
    return ClienteModel.asignar_promociones_bienvenida(conn, id_cliente)
