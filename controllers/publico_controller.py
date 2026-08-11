from fastapi import HTTPException
from config.database import execute


class PublicoController:

    @staticmethod
    def stats():
        try:
            juegos, _   = execute("SELECT COUNT(*) AS total FROM juegos WHERE estado = 'activo'")
            clientes, _ = execute(
                """SELECT COUNT(*) AS total FROM clientes c
                   JOIN usuarios u ON u.id = c.id_usuario
                   WHERE u.estado = 'activo'"""
            )
            return {
                "juegos_activos":       juegos[0]["total"],
                "clientes_registrados": clientes[0]["total"],
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# Compatibilidad con imports existentes
def stats():
    return PublicoController.stats()
