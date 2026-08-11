import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv
import os

load_dotenv()

# ── Configuración del pool (equivalente al createPool de mysql2) ──────────────
_pool_config = {
    "pool_name":          "atlantic_city_pool",
    "pool_size":          10,
    "pool_reset_session": True,
    "host":               os.getenv("DB_HOST", "localhost"),
    "user":               os.getenv("DB_USER", "root"),
    "password":           os.getenv("DB_PASSWORD", ""),
    "database":           os.getenv("DB_NAME", "atlantic_city"),
    "port":               int(os.getenv("DB_PORT", 3306)),
    "autocommit":         False,
    "charset":            "utf8mb4",
    "use_unicode":        True,
    "connection_timeout": 30,
}

# Pool inicializado de forma lazy (igual que mysql2: no conecta hasta que se pide)
_pool: pooling.MySQLConnectionPool | None = None


def _get_pool() -> pooling.MySQLConnectionPool:
    """Obtiene (o crea) el pool de conexiones de forma lazy."""
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(**_pool_config)
    return _pool


def get_connection():
    """
    Obtiene una conexión del pool, garantizando que no hay
    transacción activa pendiente (equivalente al comportamiento de mysql2).
    Cerrar con conn.close() cuando termine de usarse.
    """
    conn = _get_pool().get_connection()
    # Asegurar estado limpio — mysql-connector puede devolver conexiones
    # del pool con una transacción implícita ya iniciada
    try:
        conn.rollback()
    except Exception:
        pass
    return conn


def execute(query: str, params: tuple = None):
    """
    Ejecuta una query sin transacción explícita y devuelve (rows, lastrowid).
    Equivalente al pool.execute() de mysql2/promise.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        rows = cursor.fetchall()
        conn.commit()
        lastrowid = cursor.lastrowid
        cursor.close()
        return rows, lastrowid
    finally:
        conn.close()


# ── Prueba de conexión al importar (solo informativa, no bloquea el arranque) ──
def _test_connection():
    try:
        conn = get_connection()
        print("[OK] MySQL conectado correctamente")
        conn.close()
    except Exception as e:
        print(f"[WARN] MySQL no disponible: {e}")
        print("       Ejecuta: python database/init_db.py")


_test_connection()
