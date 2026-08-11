from config.database import execute


class ComunicacionModel:

    @staticmethod
    def crear(id_cliente: int, tipo: str, canal: str, asunto: str,
              mensaje: str, id_promocion_relacionada=None) -> int:
        _, lastrowid = execute(
            """INSERT INTO comunicaciones (id_cliente, tipo, canal, asunto, mensaje, id_promocion_relacionada)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (id_cliente, tipo, canal or "sistema", asunto, mensaje, id_promocion_relacionada or None)
        )
        return lastrowid

    @staticmethod
    def mis_comunicaciones(id_cliente: int, tipo=None, limite=50):
        query = """SELECT c.*, p.nombre as promocion_nombre
                   FROM comunicaciones c
                   LEFT JOIN promociones p ON c.id_promocion_relacionada = p.id
                   WHERE c.id_cliente = %s"""
        params = [id_cliente]
        if tipo:
            query += " AND c.tipo = %s"
            params.append(tipo)
        limite_n = int(limite) if str(limite).isdigit() else 50
        query += f" ORDER BY c.fecha_envio DESC LIMIT {limite_n}"
        rows, _ = execute(query, tuple(params))
        return rows

    @staticmethod
    def por_cliente(id: int):
        rows, _ = execute(
            """SELECT c.*, p.nombre as promocion_nombre
               FROM comunicaciones c
               LEFT JOIN promociones p ON c.id_promocion_relacionada = p.id
               WHERE c.id_cliente = %s ORDER BY c.fecha_envio DESC""",
            (id,)
        )
        return rows

    @staticmethod
    def marcar_leida(id: int, id_cliente: int):
        execute(
            "UPDATE comunicaciones SET estado = 'leida', fecha_lectura = NOW() WHERE id = %s AND id_cliente = %s",
            (id, id_cliente)
        )


# Compatibilidad con imports existentes
def crear(id_cliente, tipo, canal, asunto, mensaje, id_promocion_relacionada=None):
    return ComunicacionModel.crear(id_cliente, tipo, canal, asunto, mensaje, id_promocion_relacionada)

def mis_comunicaciones(id_cliente, tipo=None, limite=50):
    return ComunicacionModel.mis_comunicaciones(id_cliente, tipo, limite)

def por_cliente(id):
    return ComunicacionModel.por_cliente(id)

def marcar_leida(id, id_cliente):
    return ComunicacionModel.marcar_leida(id, id_cliente)
