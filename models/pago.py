from config.database import execute


class PagoModel:

    # ── Consultas ────────────────────────────────────────────────────────────

    @staticmethod
    def listar_por_cliente(id_cliente: int):
        rows, _ = execute(
            "SELECT * FROM pagos WHERE id_cliente = %s ORDER BY fecha_solicitud DESC",
            (id_cliente,)
        )
        return rows

    @staticmethod
    def listar_pendientes(estado=None):
        query = """SELECT p.*, c.nombre, c.apellido, u.correo
                   FROM pagos p
                   JOIN clientes c ON p.id_cliente = c.id
                   JOIN usuarios u ON c.id_usuario = u.id
                   WHERE 1=1"""
        params = []
        if estado:
            query += " AND p.estado = %s"
            params.append(estado)
        query += " ORDER BY p.fecha_solicitud DESC"
        rows, _ = execute(query, tuple(params))
        return rows

    @staticmethod
    def procesar(id: int, estado: str, id_empleado: int):
        execute(
            "UPDATE pagos SET estado = %s, procesado_por = %s, fecha_procesamiento = NOW() WHERE id = %s",
            (estado, id_empleado, id)
        )

    # ── Métodos transaccionales ──────────────────────────────────────────────

    @staticmethod
    def obtener_configuracion(conn, clave: str):
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT valor FROM configuraciones WHERE clave = %s", (clave,))
        row = cursor.fetchone()
        cursor.close()
        return row["valor"] if row else None

    @staticmethod
    def crear_recarga(conn, id_cliente: int, metodo: str, monto: float, referencia=None) -> int:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO pagos (id_cliente, tipo, metodo, monto, estado, referencia_transaccion, fecha_procesamiento)
               VALUES (%s, 'recarga', %s, %s, 'completado', %s, NOW())""",
            (id_cliente, metodo, monto, referencia or None)
        )
        new_id = cursor.lastrowid
        cursor.close()
        return new_id

    @staticmethod
    def crear_retiro(conn, id_cliente: int, metodo: str, monto: float) -> int:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO pagos (id_cliente, tipo, metodo, monto, estado)
               VALUES (%s, 'retiro', %s, %s, 'pendiente')""",
            (id_cliente, metodo, monto)
        )
        new_id = cursor.lastrowid
        cursor.close()
        return new_id


# Compatibilidad con imports existentes
def listar_por_cliente(id_cliente):
    return PagoModel.listar_por_cliente(id_cliente)

def listar_pendientes(estado=None):
    return PagoModel.listar_pendientes(estado)

def procesar(id, estado, id_empleado):
    return PagoModel.procesar(id, estado, id_empleado)

def obtener_configuracion(conn, clave):
    return PagoModel.obtener_configuracion(conn, clave)

def crear_recarga(conn, id_cliente, metodo, monto, referencia=None):
    return PagoModel.crear_recarga(conn, id_cliente, metodo, monto, referencia)

def crear_retiro(conn, id_cliente, metodo, monto):
    return PagoModel.crear_retiro(conn, id_cliente, metodo, monto)
