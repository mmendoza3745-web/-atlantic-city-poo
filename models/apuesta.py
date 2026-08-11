import random
from config.database import execute


class ApuestaModel:

    # ── Lógica de negocio ────────────────────────────────────────────────────

    @staticmethod
    def calcular_premio(monto: float, categoria: str, win_rate: float) -> dict:
        rand = random.random() * 100
        gano = rand < (win_rate / 2.5)
        if not gano:
            return {"gano": False, "premio": 0.0, "multiplicador": 0.0}

        rand_multi = random.random()
        if rand_multi < 0.60:
            multiplicador = 1.5 + random.random()
        elif rand_multi < 0.85:
            multiplicador = 2.5 + random.random() * 2
        elif rand_multi < 0.95:
            multiplicador = 5 + random.random() * 5
        else:
            multiplicador = 10 + random.random() * 20

        if categoria == "slots":
            multiplicador *= 0.9
        elif categoria == "blackjack":
            multiplicador *= 0.95
        elif categoria == "ruleta":
            multiplicador *= 0.85

        return {"gano": True, "premio": monto * multiplicador, "multiplicador": multiplicador}

    # ── Métodos transaccionales ──────────────────────────────────────────────

    @staticmethod
    def crear(conn, id_cliente: int, id_juego: int, monto: float,
              monto_cubierto: float, id_promocion=None) -> int:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO apuestas (id_cliente, id_juego, monto, monto_cubierto_promo,
                                      estado, resultado, id_promocion_aplicada)
               VALUES (%s, %s, %s, %s, 'jugando', 'pendiente', %s)""",
            (id_cliente, id_juego, monto, monto_cubierto, id_promocion or None)
        )
        new_id = cursor.lastrowid
        cursor.close()
        return new_id

    @staticmethod
    def insertar_premio(conn, id_apuesta: int, id_cliente: int, premio_total: float,
                        multiplicador: float, descripcion: str, bono_extra: float, id_promocion=None):
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO premios (id_apuesta, id_cliente, monto_premio, tipo_premio,
                                    multiplicador, descripcion, bono_extra, id_promocion_bono)
               VALUES (%s, %s, %s, 'dinero', %s, %s, %s, %s)""",
            (id_apuesta, id_cliente, premio_total, multiplicador, descripcion, bono_extra, id_promocion or None)
        )
        cursor.close()

    @staticmethod
    def finalizar(conn, id_apuesta: int, resultado_texto: str):
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE apuestas SET estado = "finalizada", resultado = %s, fecha_finalizacion = NOW() WHERE id = %s',
            (resultado_texto, id_apuesta)
        )
        cursor.close()

    # ── Consultas ────────────────────────────────────────────────────────────

    @staticmethod
    def historial(id_cliente: int, limite=50, offset=0):
        limite_n = int(limite) if str(limite).isdigit() else 50
        offset_n = int(offset) if str(offset).isdigit() else 0
        rows, _ = execute(
            f"""SELECT a.*, j.nombre as juego_nombre, j.categoria, p.monto_premio, p.multiplicador
                FROM apuestas a
                JOIN juegos j ON a.id_juego = j.id
                LEFT JOIN premios p ON a.id = p.id_apuesta
                WHERE a.id_cliente = %s
                ORDER BY a.fecha_apuesta DESC LIMIT {limite_n} OFFSET {offset_n}""",
            (id_cliente,)
        )
        return rows


# Instancia global para compatibilidad con imports existentes
def calcular_premio(monto, categoria, win_rate):
    return ApuestaModel.calcular_premio(monto, categoria, win_rate)

def crear(conn, id_cliente, id_juego, monto, monto_cubierto, id_promocion=None):
    return ApuestaModel.crear(conn, id_cliente, id_juego, monto, monto_cubierto, id_promocion)

def insertar_premio(conn, id_apuesta, id_cliente, premio_total, multiplicador, descripcion, bono_extra, id_promocion=None):
    return ApuestaModel.insertar_premio(conn, id_apuesta, id_cliente, premio_total, multiplicador, descripcion, bono_extra, id_promocion)

def finalizar(conn, id_apuesta, resultado_texto):
    return ApuestaModel.finalizar(conn, id_apuesta, resultado_texto)

def historial(id_cliente, limite=50, offset=0):
    return ApuestaModel.historial(id_cliente, limite, offset)
