import json
from config.database import execute


class EmpleadoModel:

    # ── Transaccionales ──────────────────────────────────────────────────────

    @staticmethod
    def crear(conn, id_usuario: int, nombre: str, apellido: str, telefono=None) -> int:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO empleados (id_usuario, nombre, apellido, cargo, departamento, telefono)
               VALUES (%s, %s, %s, 'Pendiente', 'General', %s)""",
            (id_usuario, nombre, apellido, telefono or None)
        )
        new_id = cursor.lastrowid
        cursor.close()
        return new_id

    @staticmethod
    def buscar_id_usuario(conn, id: int):
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id_usuario FROM empleados WHERE id = %s", (id,))
        row = cursor.fetchone()
        cursor.close()
        return row

    @staticmethod
    def actualizar_rol_permisos(conn, id: int, cargo=None, departamento=None, permisos=None):
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE empleados SET
                 cargo = COALESCE(%s, cargo),
                 departamento = COALESCE(%s, departamento),
                 permisos = COALESCE(%s, permisos)
               WHERE id = %s""",
            (cargo or None, departamento or None,
             json.dumps(permisos) if permisos else None, id)
        )
        cursor.close()

    # ── Consultas ────────────────────────────────────────────────────────────

    @staticmethod
    def dashboard():
        clientes, _          = execute("SELECT COUNT(*) as total FROM clientes")
        apuestas_hoy, _      = execute(
            "SELECT COUNT(*) as total, COALESCE(SUM(monto), 0) as volumen FROM apuestas WHERE DATE(fecha_apuesta) = CURDATE()"
        )
        reclamos_pend, _     = execute(
            "SELECT COUNT(*) as total FROM reclamos WHERE estado IN ('pendiente', 'proceso')"
        )
        pagos_pend, _        = execute(
            "SELECT COUNT(*) as total, COALESCE(SUM(monto), 0) as monto FROM pagos WHERE estado = 'pendiente' AND tipo = 'retiro'"
        )
        visitas_hoy, _       = execute(
            "SELECT COUNT(DISTINCT id_usuario) as total FROM visitas WHERE DATE(fecha_entrada) = CURDATE()"
        )
        return {
            "total_clientes":           clientes[0]["total"],
            "apuestas_hoy":             apuestas_hoy[0]["total"],
            "volumen_hoy":              apuestas_hoy[0]["volumen"],
            "reclamos_pendientes":      reclamos_pend[0]["total"],
            "retiros_pendientes":       pagos_pend[0]["total"],
            "monto_retiros_pendientes": pagos_pend[0]["monto"],
            "visitas_hoy":              visitas_hoy[0]["total"],
        }

    @staticmethod
    def trafico_por_hora(desde=None, hasta=None, tipo=None):
        query_horas = """
            SELECT HOUR(fecha_entrada) AS hora,
                   COUNT(*) AS visitas,
                   COUNT(DISTINCT id_usuario) AS usuarios_unicos,
                   ROUND(AVG(duracion_segundos)/60, 1) AS duracion_promedio_min
            FROM visitas WHERE 1=1"""
        params_h = []
        if desde:
            query_horas += " AND DATE(fecha_entrada) >= %s"
            params_h.append(desde)
        if hasta:
            query_horas += " AND DATE(fecha_entrada) <= %s"
            params_h.append(hasta)
        if tipo:
            query_horas += " AND tipo_usuario = %s"
            params_h.append(tipo)
        query_horas += " GROUP BY HOUR(fecha_entrada) ORDER BY hora"
        horas, _ = execute(query_horas, tuple(params_h))

        resumen, _ = execute(
            """SELECT
                   COUNT(CASE WHEN DATE(fecha_entrada) = CURDATE() THEN 1 END) AS hoy,
                   COUNT(CASE WHEN DATE(fecha_entrada) = DATE_SUB(CURDATE(),INTERVAL 1 DAY) THEN 1 END) AS ayer,
                   COUNT(DISTINCT CASE WHEN DATE(fecha_entrada) = CURDATE() THEN id_usuario END) AS usuarios_hoy,
                   COUNT(DISTINCT CASE WHEN DATE(fecha_entrada) = DATE_SUB(CURDATE(),INTERVAL 1 DAY) THEN id_usuario END) AS usuarios_ayer
               FROM visitas
               WHERE tipo_usuario = COALESCE(%s, tipo_usuario)""",
            (tipo,)
        )
        hora_pico = max(horas, key=lambda x: x["visitas"]) if horas else None
        return {"por_hora": horas, "resumen": resumen[0] if resumen else {}, "hora_pico": hora_pico}

    @staticmethod
    def visitas(desde=None, hasta=None, tipo=None, limite=100):
        query = """SELECT v.*, u.correo, c.nombre, c.apellido
                   FROM visitas v
                   LEFT JOIN usuarios u ON v.id_usuario = u.id
                   LEFT JOIN clientes c ON u.id = c.id_usuario WHERE 1=1"""
        params = []
        if desde:
            query += " AND DATE(v.fecha_entrada) >= %s"
            params.append(desde)
        if hasta:
            query += " AND DATE(v.fecha_entrada) <= %s"
            params.append(hasta)
        if tipo:
            query += " AND v.tipo_usuario = %s"
            params.append(tipo)
        limite_n = int(limite) if str(limite).isdigit() else 100
        query += f" ORDER BY v.fecha_entrada DESC LIMIT {limite_n}"
        rows, _ = execute(query, tuple(params))
        return rows

    @staticmethod
    def reporte_clientes(tier=None, desde=None, hasta=None):
        query = "SELECT * FROM v_clientes_activos WHERE 1=1"
        params = []
        if tier:
            query += " AND tier = %s"
            params.append(tier)
        if desde:
            query += " AND ultima_apuesta >= %s"
            params.append(desde)
        if hasta:
            query += " AND ultima_apuesta <= %s"
            params.append(hasta)
        query += " ORDER BY total_apuestas DESC LIMIT 200"
        rows, _ = execute(query, tuple(params))
        return rows

    @staticmethod
    def listar(activo=None, cargo=None):
        query = """SELECT e.*, u.correo, u.tipo_usuario, u.estado, u.ultimo_acceso
                   FROM empleados e JOIN usuarios u ON e.id_usuario = u.id WHERE 1=1"""
        params = []
        if activo is not None:
            query += " AND e.activo = %s"
            params.append(1 if activo == "true" else 0)
        if cargo:
            query += " AND e.cargo = %s"
            params.append(cargo)
        query += " ORDER BY e.fecha_registro DESC"
        rows, _ = execute(query, tuple(params))
        return rows

    @staticmethod
    def obtener_por_id(id: int):
        rows, _ = execute(
            """SELECT e.*, u.correo, u.tipo_usuario, u.estado
               FROM empleados e JOIN usuarios u ON e.id_usuario = u.id WHERE e.id = %s""",
            (id,)
        )
        return rows[0] if rows else None

    @staticmethod
    def cambiar_estado(id: int, activo: bool):
        execute("UPDATE empleados SET activo = %s WHERE id = %s", (1 if activo else 0, id))

    @staticmethod
    def segmentacion(frecuencia=None, gasto=None):
        query = """
            SELECT c.id, c.nombre, c.apellido, c.tier, u.correo,
              COUNT(DISTINCT v.id) as total_visitas,
              COALESCE(SUM(a.monto), 0) as gasto_acumulado,
              CASE WHEN COUNT(DISTINCT v.id) >= 20 THEN 'Frecuente'
                   WHEN COUNT(DISTINCT v.id) >= 5  THEN 'Regular'
                   ELSE 'Ocasional' END as segmento_frecuencia,
              CASE WHEN COALESCE(SUM(a.monto), 0) >= 5000 THEN 'Alto gasto'
                   WHEN COALESCE(SUM(a.monto), 0) >= 1000 THEN 'Gasto medio'
                   ELSE 'Bajo gasto' END as segmento_gasto
            FROM clientes c
            JOIN usuarios u ON c.id_usuario = u.id
            LEFT JOIN visitas v ON v.id_usuario = u.id
            LEFT JOIN apuestas a ON a.id_cliente = c.id
            GROUP BY c.id"""
        conditions = []
        if frecuencia:
            conditions.append(f"segmento_frecuencia = '{frecuencia}'")
        if gasto:
            conditions.append(f"segmento_gasto = '{gasto}'")
        if conditions:
            query += " HAVING " + " AND ".join(conditions)
        query += " ORDER BY gasto_acumulado DESC"
        rows, _ = execute(query)
        return rows

    @staticmethod
    def reporte_interacciones(tipo=None, tier=None, desde=None, hasta=None, limite=100):
        query = """
            SELECT interacciones.*, cl.nombre, cl.apellido, cl.tier
            FROM (
              SELECT a.id_cliente, 'apuesta' as tipo, CONCAT('Apuesta de S/ ', a.monto) as detalle, a.monto, a.fecha_apuesta as fecha FROM apuestas a
              UNION ALL
              SELECT p.id_cliente, 'pago' as tipo, CONCAT(p.tipo, ' vía ', p.metodo) as detalle, p.monto, p.fecha_solicitud as fecha FROM pagos p
              UNION ALL
              SELECT r.id_cliente, 'reclamo' as tipo, r.motivo as detalle, NULL as monto, r.fecha_creacion as fecha FROM reclamos r
              UNION ALL
              SELECT c.id_cliente, 'comunicacion' as tipo, c.asunto as detalle, NULL as monto, c.fecha_envio as fecha FROM comunicaciones c
            ) as interacciones
            JOIN clientes cl ON interacciones.id_cliente = cl.id
            WHERE 1=1"""
        params = []
        if tipo:
            query += " AND interacciones.tipo = %s"
            params.append(tipo)
        if tier:
            query += " AND cl.tier = %s"
            params.append(tier)
        if desde:
            query += " AND DATE(interacciones.fecha) >= %s"
            params.append(desde)
        if hasta:
            query += " AND DATE(interacciones.fecha) <= %s"
            params.append(hasta)
        limite_n = int(limite) if str(limite).isdigit() else 100
        query += f" ORDER BY interacciones.fecha DESC LIMIT {limite_n}"
        rows, _ = execute(query, tuple(params))
        return rows


# Compatibilidad con imports existentes
def crear(conn, id_usuario, nombre, apellido, telefono=None):
    return EmpleadoModel.crear(conn, id_usuario, nombre, apellido, telefono)

def buscar_id_usuario(conn, id):
    return EmpleadoModel.buscar_id_usuario(conn, id)

def actualizar_rol_permisos(conn, id, cargo=None, departamento=None, permisos=None):
    return EmpleadoModel.actualizar_rol_permisos(conn, id, cargo, departamento, permisos)

def dashboard():
    return EmpleadoModel.dashboard()

def trafico_por_hora(desde=None, hasta=None, tipo=None):
    return EmpleadoModel.trafico_por_hora(desde, hasta, tipo)

def visitas(desde=None, hasta=None, tipo=None, limite=100):
    return EmpleadoModel.visitas(desde, hasta, tipo, limite)

def reporte_clientes(tier=None, desde=None, hasta=None):
    return EmpleadoModel.reporte_clientes(tier, desde, hasta)

def listar(activo=None, cargo=None):
    return EmpleadoModel.listar(activo, cargo)

def obtener_por_id(id):
    return EmpleadoModel.obtener_por_id(id)

def cambiar_estado(id, activo):
    return EmpleadoModel.cambiar_estado(id, activo)

def segmentacion(frecuencia=None, gasto=None):
    return EmpleadoModel.segmentacion(frecuencia, gasto)

def reporte_interacciones(tipo=None, tier=None, desde=None, hasta=None, limite=100):
    return EmpleadoModel.reporte_interacciones(tipo, tier, desde, hasta, limite)
