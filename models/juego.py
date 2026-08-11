from config.database import execute


class JuegoModel:

    # ── Consultas ────────────────────────────────────────────────────────────

    @staticmethod
    def listar(categoria=None, estado="activo"):
        query = "SELECT * FROM juegos WHERE estado = %s"
        params = [estado]
        if categoria:
            query += " AND categoria = %s"
            params.append(categoria)
        query += " ORDER BY categoria, nombre"
        rows, _ = execute(query, tuple(params))
        return rows

    @staticmethod
    def obtener_por_id(id: int):
        rows, _ = execute("SELECT * FROM juegos WHERE id = %s", (id,))
        return rows[0] if rows else None

    @staticmethod
    def crear(nombre: str, categoria: str, descripcion: str,
              min_apuesta: float, max_apuesta: float, win_rate: float, volatilidad: str) -> int:
        _, lastrowid = execute(
            """INSERT INTO juegos (nombre, categoria, descripcion, min_apuesta, max_apuesta, win_rate, volatilidad)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (nombre, categoria, descripcion, min_apuesta, max_apuesta, win_rate, volatilidad)
        )
        return lastrowid

    # ── Métodos transaccionales ──────────────────────────────────────────────

    @staticmethod
    def obtener_activo_para_apostar(conn, id_juego: int):
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM juegos WHERE id = %s AND estado = "activo"', (id_juego,))
        row = cursor.fetchone()
        cursor.close()
        return row


# Compatibilidad con imports existentes
def listar(categoria=None, estado="activo"):
    return JuegoModel.listar(categoria, estado)

def obtener_por_id(id):
    return JuegoModel.obtener_por_id(id)

def crear(nombre, categoria, descripcion, min_apuesta, max_apuesta, win_rate, volatilidad):
    return JuegoModel.crear(nombre, categoria, descripcion, min_apuesta, max_apuesta, win_rate, volatilidad)

def obtener_activo_para_apostar(conn, id_juego):
    return JuegoModel.obtener_activo_para_apostar(conn, id_juego)
