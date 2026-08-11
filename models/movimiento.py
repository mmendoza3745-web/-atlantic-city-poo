from config.database import execute


class MovimientoModel:

    # ── Consultas ────────────────────────────────────────────────────────────

    @staticmethod
    def historial(id_cliente: int, tipo=None, desde=None, hasta=None, limite=50, offset=0):
        limite = int(limite) if limite else 50
        offset = int(offset) if offset else 0
        conditions = ["m.id_cliente = %s"]
        params = [id_cliente]
        if tipo:
            conditions.append("m.tipo = %s")
            params.append(tipo)
        if desde:
            conditions.append("m.fecha >= %s")
            params.append(desde)
        if hasta:
            conditions.append("m.fecha <= %s")
            params.append(hasta)
        where = " AND ".join(conditions)
        query = f"SELECT m.* FROM v_movimientos_cliente m WHERE {where} ORDER BY m.fecha DESC LIMIT {limite} OFFSET {offset}"
        rows, _ = execute(query, tuple(params))
        return rows

    @staticmethod
    def resumen(id_cliente: int):
        rows, _ = execute(
            "SELECT tipo, COUNT(*) as cantidad, SUM(monto) as total FROM movimientos WHERE id_cliente = %s GROUP BY tipo",
            (id_cliente,)
        )
        return rows

    # ── Métodos transaccionales ──────────────────────────────────────────────

    @staticmethod
    def registrar(conn, id_cliente: int, tipo: str, detalle: str, monto: float,
                  saldo_anterior: float, saldo_resultante: float,
                  id_referencia=None, id_apuesta=None, id_pago=None):
        cursor = conn.cursor()
        if id_referencia is not None:
            cursor.execute(
                """INSERT INTO movimientos (id_cliente, tipo, detalle, monto, saldo_anterior, saldo_resultante, id_referencia)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (id_cliente, tipo, detalle, monto, saldo_anterior, saldo_resultante, id_referencia)
            )
        elif id_apuesta is not None:
            cursor.execute(
                """INSERT INTO movimientos (id_cliente, tipo, detalle, monto, saldo_anterior, saldo_resultante, id_apuesta)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (id_cliente, tipo, detalle, monto, saldo_anterior, saldo_resultante, id_apuesta)
            )
        elif id_pago is not None:
            cursor.execute(
                """INSERT INTO movimientos (id_cliente, tipo, detalle, monto, saldo_anterior, saldo_resultante, id_pago)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (id_cliente, tipo, detalle, monto, saldo_anterior, saldo_resultante, id_pago)
            )
        else:
            cursor.execute(
                """INSERT INTO movimientos (id_cliente, tipo, detalle, monto, saldo_anterior, saldo_resultante)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (id_cliente, tipo, detalle, monto, saldo_anterior, saldo_resultante)
            )
        cursor.close()


# Compatibilidad con imports existentes
def historial(id_cliente, tipo=None, desde=None, hasta=None, limite=50, offset=0):
    return MovimientoModel.historial(id_cliente, tipo, desde, hasta, limite, offset)

def resumen(id_cliente):
    return MovimientoModel.resumen(id_cliente)

def registrar(conn, id_cliente, tipo, detalle, monto, saldo_anterior, saldo_resultante,
              id_referencia=None, id_apuesta=None, id_pago=None):
    return MovimientoModel.registrar(conn, id_cliente, tipo, detalle, monto,
                                      saldo_anterior, saldo_resultante,
                                      id_referencia, id_apuesta, id_pago)
