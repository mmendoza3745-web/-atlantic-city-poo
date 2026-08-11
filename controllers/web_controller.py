import os
from fastapi import HTTPException
from fastapi.responses import FileResponse

VIEWS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "views")


class WebController:

    @staticmethod
    def index():
        path = os.path.join(VIEWS_DIR, "index.html")
        if not os.path.exists(path):
            raise HTTPException(status_code=404, detail="index.html no encontrado.")
        return FileResponse(path, media_type="text/html")

    @staticmethod
    def empleado():
        path = os.path.join(VIEWS_DIR, "empleado.html")
        if not os.path.exists(path):
            raise HTTPException(status_code=404, detail="empleado.html no encontrado.")
        return FileResponse(path, media_type="text/html")


# Compatibilidad con imports existentes
def index():
    return WebController.index()

def empleado():
    return WebController.empleado()
