"""
Pruebas integrales — Registrar Promoción
==========================================
Cubren dos capas:
  · Modelo      (models/promocion.py)              — PromocionModel.crear
  · Controlador (controllers/promocion_controller.py) — PromocionController.crear

Patrón: pytest + unittest.mock (sin BD real, sin servidor levantado),
misma convención que tests/test_registrar_cliente.py.
"""

import pytest
from unittest.mock import MagicMock, patch

import models.promocion as Promocion
from controllers.promocion_controller import PromocionController


# ═══════════════════════════════════════════════════════════════════
# FIXTURES COMPARTIDAS
# ═══════════════════════════════════════════════════════════════════

def _body_promocion_completa():
    """Cuerpo mínimo válido para registrar una promoción."""
    return {
        "nombre":        "Bono Fin de Semana",
        "descripcion":   "20% extra en depósitos de sábado y domingo",
        "tipo":          "bono_porcentaje",
        "valor":         0.20,
        "min_apuesta":   50.0,
        "max_beneficio": 500.0,
        "fecha_inicio":  "2026-08-01",
        "fecha_fin":     "2026-08-31",
        "usos_maximos":  2,
        "tier_objetivo": "Gold",
    }


def _token_admin():
    """Request simulada con payload de admin en request.state.usuario."""
    request = MagicMock()
    request.state.usuario = {"id": 1, "tipo_usuario": "admin"}
    return request


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 1 — MODELO: PromocionModel.crear
# ═══════════════════════════════════════════════════════════════════

class TestModeloCrearPromocion:
    """Verifica que el INSERT al modelo se ejecuta con los parámetros correctos."""

    def test_crear_devuelve_id(self):
        with patch("models.promocion.execute") as mock_exec:
            mock_exec.return_value = (None, 9)
            nuevo_id = Promocion.crear(
                nombre="Cashback Semanal", descripcion="12% de vuelta",
                tipo="cashback", valor=0.12, min_apuesta=0.0, max_beneficio=2000.0,
                fecha_inicio="2026-08-01", fecha_fin="2026-12-31",
                usos_maximos=1, tier_objetivo="Platinum", creado_por=1
            )
        assert nuevo_id == 9

    def test_crear_llama_insert_con_campos_correctos(self):
        with patch("models.promocion.execute") as mock_exec:
            mock_exec.return_value = (None, 1)
            Promocion.crear(
                nombre="Apuesta Gratis", descripcion="Apuesta gratis de bienvenida",
                tipo="apuesta_gratis", valor=25.0, min_apuesta=0.0, max_beneficio=25.0,
                fecha_inicio="2026-01-01", fecha_fin="2026-12-31",
                usos_maximos=1, tier_objetivo="Bronze", creado_por=3
            )
        sql, params = mock_exec.call_args[0]
        assert "INSERT INTO promociones" in sql
        assert params[0] == "Apuesta Gratis"      # nombre
        assert params[2] == "apuesta_gratis"       # tipo
        assert params[3] == 25.0                   # valor
        assert params[10] == 3                      # creado_por

    def test_crear_usa_valores_none_correctamente(self):
        """Campos opcionales (ej. usos_maximos) deben poder ir como NULL."""
        with patch("models.promocion.execute") as mock_exec:
            mock_exec.return_value = (None, 2)
            Promocion.crear(
                nombre="Promo sin límite", descripcion="Sin tope de usos",
                tipo="bono_porcentaje", valor=0.10, min_apuesta=0.0, max_beneficio=100.0,
                fecha_inicio="2026-01-01", fecha_fin="2026-12-31",
                usos_maximos=None, tier_objetivo=None, creado_por=1
            )
        params = mock_exec.call_args[0][1]
        assert params[8] is None   # usos_maximos
        assert params[9] is None   # tier_objetivo


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 2 — CONTROLADOR: PromocionController.crear — caso feliz
# ═══════════════════════════════════════════════════════════════════

class TestControladorRegistrarPromocionCasoFeliz:

    def _registrar(self, body=None):
        body = body or _body_promocion_completa()
        with patch("controllers.promocion_controller.Promocion.crear", return_value=15):
            return PromocionController.crear(_token_admin(), body)

    def test_retorna_status_201(self):
        resultado = self._registrar()
        assert resultado.status_code == 201

    def test_retorna_id_de_la_promocion(self):
        resultado = self._registrar()
        import json
        contenido = json.loads(resultado.body)
        assert contenido["id"] == 15

    def test_retorna_mensaje_exitoso(self):
        resultado = self._registrar()
        import json
        contenido = json.loads(resultado.body)
        assert contenido["mensaje"] == "Promoción creada."

    def test_usa_id_del_admin_como_creado_por(self):
        """El creador debe tomarse del token, no del body enviado por el cliente."""
        with patch("controllers.promocion_controller.Promocion.crear", return_value=1) as mock_crear:
            PromocionController.crear(_token_admin(), _body_promocion_completa())
        assert mock_crear.call_args.kwargs["creado_por"] == 1

    def test_pasa_tipo_y_valor_correctos_al_modelo(self):
        with patch("controllers.promocion_controller.Promocion.crear", return_value=1) as mock_crear:
            PromocionController.crear(_token_admin(), _body_promocion_completa())
        kwargs = mock_crear.call_args.kwargs
        assert kwargs["tipo"] == "bono_porcentaje"
        assert kwargs["valor"] == 0.20
        assert kwargs["tier_objetivo"] == "Gold"


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 3 — CONTROLADOR: PromocionController.crear — error de BD
# ═══════════════════════════════════════════════════════════════════

class TestControladorRegistrarPromocionErrorBD:

    def test_error_en_bd_lanza_500(self):
        with patch("controllers.promocion_controller.Promocion.crear",
                    side_effect=Exception("BD caida")):
            with pytest.raises(Exception) as exc:
                PromocionController.crear(_token_admin(), _body_promocion_completa())
        # AuthController envuelve cualquier excepción en HTTPException(500)
        from fastapi import HTTPException
        assert isinstance(exc.value, HTTPException)
        assert exc.value.status_code == 500