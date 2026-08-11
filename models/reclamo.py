import time
import random
import string
from config.database import execute


class ReclamoModel:

    # ── Lógica de negocio ────────────────────────────────────────────────────

    @staticmethod
    def generar_codigo() -> str:
        base36 = ""
        n = int(time.time() * 1000)
        chars = "0123456789abcdefghijklmnopqrstuvwxyz"
        while n:
            base36 = chars[n % 36] + base36
            n //= 36
        sufijo = "".join(random.choices(string.ascii_uppercase + string.digits, k=3))
        return f"REC-{base36.upper()}{sufijo}"

    # ── Consultas / escritura ────────────────────────────────────────────────

    @staticmethod
    def crear(id_cliente: int, motivo: str, descripcion: str) -> dict:
        codigo = ReclamoModel.generar_codigo()
        _, lastrowid = execute(
            """INSERT INTO reclamos (id_cliente, codigo, motivo, descripcion, estado, prioridad)
               VALUES (%s, %s, %s, %s, 'pendiente', 'media')""",
            (id_cliente, codigo, motivo, descripcion)
        )
        return {"id": lastrowid, "codigo": codigo}

    @staticmethod
    def mis_reclamos(id_cliente: int):
        rows, _ = execute(
            """SELECT r.*, CONCAT(e.nombre, ' ', e.apellido) as empleado_nombre
               FROM reclamos r
               LEFT JOIN empleados e ON r.id_empleado_asignado = e.id
               WHERE r.id_cliente = %s ORDER BY r.fecha_creacion DESC""",
            (id_cliente,)
        )
        return rows

    @staticmethod
    def listar_empleado(estado=None, prioridad=None, limite=50, offset=0):
        query = "SELECT * FROM v_reclamos_completo WHERE 1=1"
        params = []
        if estado:
            query += " AND estado = %s"
            params.append(estado)
        if prioridad:
            query += " AND prioridad = %s"
            params.append(prioridad)
        limite_n = int(limite) if str(limite).isdigit() else 50
        offset_n = int(offset) if str(offset).isdigit() else 0
        query += f" ORDER BY FIELD(prioridad, 'critica','alta','media','baja'), fecha_creacion DESC LIMIT {limite_n} OFFSET {offset_n}"
        rows, _ = execute(query, tuple(params))
        return rows

    @staticmethod
    def atender(id: int, estado=None, respuesta=None, prioridad=None, id_empleado=None):
        updates = []
        params = []
        if estado:
            updates.append("estado = %s")
            params.append(estado)
        if respuesta:
            updates.append("respuesta_empleado = %s")
            params.append(respuesta)
        if prioridad:
            updates.append("prioridad = %s")
            params.append(prioridad)
        updates.append("id_empleado_asignado = %s")
        params.append(id_empleado)
        if estado in ("resuelto", "rechazado"):
            updates.append("fecha_cierre = NOW()")
        params.append(id)
        execute(f"UPDATE reclamos SET {', '.join(updates)} WHERE id = %s", tuple(params))


# Compatibilidad con imports existentes
def generar_codigo():
    return ReclamoModel.generar_codigo()

def crear(id_cliente, motivo, descripcion):
    return ReclamoModel.crear(id_cliente, motivo, descripcion)

def mis_reclamos(id_cliente):
    return ReclamoModel.mis_reclamos(id_cliente)

def listar_empleado(estado=None, prioridad=None, limite=50, offset=0):
    return ReclamoModel.listar_empleado(estado, prioridad, limite, offset)

def atender(id, estado=None, respuesta=None, prioridad=None, id_empleado=None):
    return ReclamoModel.atender(id, estado, respuesta, prioridad, id_empleado)
