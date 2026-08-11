"""
Pruebas integrales — Registrar Cliente
=======================================
Cubren dos capas:
  · Modelo  (models/cliente.py)      — crear, asignar_promociones_bienvenida, calcular_tier
  · Controlador (controllers/cliente_controller.py) — registrar_por_empleado

Patrón: pytest + unittest.mock (sin BD real, sin servidor levantado).
"""

import pytest
from unittest.mock import MagicMock, patch
from fastapi import HTTPException

import models.cliente as Cliente
import models.usuario as Usuario
from controllers.cliente_controller import ClienteController


# ═══════════════════════════════════════════════════════════════════
# FIXTURES COMPARTIDAS
# ═══════════════════════════════════════════════════════════════════

def _mock_conn():
    """Devuelve una conexión MySQL simulada lista para usar."""
    conn = MagicMock()
    cursor = MagicMock()
    cursor.lastrowid = 1
    conn.cursor.return_value = cursor
    return conn, cursor


def _token_empleado():
    """
    Request simulada con payload de empleado en request.state.usuario.
    Suficiente para que ClienteController no llame al middleware real.
    """
    request = MagicMock()
    request.state.usuario = {
        "id": 1,
        "tipo_usuario": "empleado",
        "id_empleado": 1,
        "nombre": "Ana Lopez",
    }
    return request


def _body_registro_completo():
    """Cuerpo mínimo válido para registrar un cliente."""
    return {
        "correo":           "juan.perez@ejemplo.com",
        "contrasena":       "Segura123",
        "nombre":           "Juan",
        "apellido":         "Perez",
        "telefono":         "099123456",
        "direccion":        "Av. Libertad 1234",
        "fecha_nacimiento": "1990-05-15",
        "dni":              "12345678",
    }


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 1 — MODELO: ClienteModel.crear
# ═══════════════════════════════════════════════════════════════════

class TestModeloCrearCliente:
    """Verifica que el INSERT al modelo se ejecuta con los parámetros correctos."""

    def test_crear_devuelve_id(self):
        """crear() retorna el lastrowid del cursor."""
        conn, cursor = _mock_conn()
        cursor.lastrowid = 7

        id_nuevo = Cliente.crear(conn, 1, "Juan", "Perez",
                                 "099000000", "Av. 1", "1990-01-01", "11111111", 1000.0)

        assert id_nuevo == 7
        assert cursor.execute.called

    def test_crear_llama_insert_con_campos_correctos(self):
        """El INSERT incluye id_usuario, nombre, apellido, dni y saldo."""
        conn, cursor = _mock_conn()

        Cliente.crear(conn, 2, "Maria", "Garcia", None, None, "1985-03-10", "99999999", 500.0)

        args = cursor.execute.call_args[0]
        sql, params = args[0], args[1]

        assert "INSERT INTO clientes" in sql
        assert params[0] == 2        # id_usuario
        assert params[1] == "Maria"  # nombre
        assert params[2] == "Garcia" # apellido
        assert params[6] == "99999999"  # dni
        assert params[7] == 500.0    # saldo

    def test_crear_telefono_none_se_guarda_null(self):
        """telefono=None debe enviarse como NULL (no cadena vacía)."""
        conn, cursor = _mock_conn()

        Cliente.crear(conn, 3, "Luis", "Diaz", None, None, "2000-07-20", "55555555", 0.0)

        params = cursor.execute.call_args[0][1]
        assert params[3] is None  # telefono → NULL


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 2 — MODELO: asignar_promociones_bienvenida
# ═══════════════════════════════════════════════════════════════════

class TestModeloPromocionBienvenida:

    def test_asigna_promociones_insert_ejecutado(self):
        """Debe ejecutar un INSERT para asignar promos al cliente nuevo."""
        conn, cursor = _mock_conn()

        Cliente.asignar_promociones_bienvenida(conn, id_cliente=5)

        assert cursor.execute.called
        sql = cursor.execute.call_args[0][0]
        assert "INSERT INTO cliente_promociones" in sql

    def test_asigna_promociones_usa_id_cliente_correcto(self):
        """El parámetro %s corresponde al id_cliente enviado."""
        conn, cursor = _mock_conn()

        Cliente.asignar_promociones_bienvenida(conn, id_cliente=42)

        params = cursor.execute.call_args[0][1]
        assert params[0] == 42


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 3 — MODELO: calcular_tier
# ═══════════════════════════════════════════════════════════════════

class TestModeloCalcularTier:

    @pytest.mark.parametrize("xp, tier_esperado", [
        (0,     "Bronze"),
        (999,   "Bronze"),
        (1000,  "Silver"),
        (2999,  "Silver"),
        (3000,  "Gold"),
        (6999,  "Gold"),
        (7000,  "Platinum"),
        (14999, "Platinum"),
        (15000, "Elite"),
        (99999, "Elite"),
    ])
    def test_tier_segun_xp(self, xp, tier_esperado):
        tier, _ = Cliente.ClienteModel.calcular_tier(xp)
        assert tier == tier_esperado

    def test_elite_xp_para_siguiente_es_cero(self):
        """En el tier máximo no hay siguiente umbral."""
        _, xp_siguiente = Cliente.ClienteModel.calcular_tier(20000)
        assert xp_siguiente == 0

    def test_bronze_xp_para_siguiente_correcto(self):
        _, xp_siguiente = Cliente.ClienteModel.calcular_tier(300)
        assert xp_siguiente == 700  # 1000 - 300


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 4 — CONTROLADOR: registrar_por_empleado — caso feliz
# ═══════════════════════════════════════════════════════════════════

class TestControladorRegistrarClienteCasoFeliz:

    def _registrar(self, body=None):
        """Ejecuta registrar_por_empleado con todos los mocks necesarios."""
        body = body or _body_registro_completo()
        conn, cursor = _mock_conn()
        cursor.lastrowid = 1

        with patch("controllers.cliente_controller.get_connection", return_value=conn), \
             patch("models.usuario.existe_por_correo", return_value=False),           \
             patch("models.usuario.crear", return_value=1),                           \
             patch("models.usuario.obtener_configuracion", return_value="1000.00"),   \
             patch("models.cliente.crear", return_value=1),                           \
             patch("models.cliente.asignar_promociones_bienvenida"):

            request = _token_empleado()
            return ClienteController.registrar_por_empleado(request, body)

    def test_retorna_mensaje_exitoso(self):
        resultado = self._registrar()
        assert resultado["mensaje"] == "Cliente registrado exitosamente."

    def test_retorna_id_usuario_e_id_cliente(self):
        resultado = self._registrar()
        assert "id_usuario" in resultado
        assert "id_cliente" in resultado

    def test_ids_son_enteros_positivos(self):
        resultado = self._registrar()
        assert isinstance(resultado["id_usuario"], int)
        assert isinstance(resultado["id_cliente"], int)
        assert resultado["id_usuario"] > 0
        assert resultado["id_cliente"] > 0

    def test_hace_commit_en_transaccion(self):
        body = _body_registro_completo()
        conn, _ = _mock_conn()

        with patch("controllers.cliente_controller.get_connection", return_value=conn), \
             patch("models.usuario.existe_por_correo", return_value=False),            \
             patch("models.usuario.crear", return_value=1),                            \
             patch("models.usuario.obtener_configuracion", return_value="1000.00"),    \
             patch("models.cliente.crear", return_value=1),                            \
             patch("models.cliente.asignar_promociones_bienvenida"):

            ClienteController.registrar_por_empleado(_token_empleado(), body)

        conn.commit.assert_called_once()
        conn.close.assert_called_once()


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 5 — CONTROLADOR: registrar_por_empleado — validaciones 400
# ═══════════════════════════════════════════════════════════════════

class TestControladorRegistrarClienteValidaciones:

    def _registrar_body(self, body):
        with patch("controllers.cliente_controller.get_connection"):
            request = _token_empleado()
            return ClienteController.registrar_por_empleado(request, body)

    def test_sin_correo_lanza_400(self):
        body = _body_registro_completo()
        body["correo"] = ""
        with pytest.raises(HTTPException) as exc:
            self._registrar_body(body)
        assert exc.value.status_code == 400

    def test_sin_contrasena_lanza_400(self):
        body = _body_registro_completo()
        body["contrasena"] = ""
        with pytest.raises(HTTPException) as exc:
            self._registrar_body(body)
        assert exc.value.status_code == 400

    def test_sin_nombre_lanza_400(self):
        body = _body_registro_completo()
        body["nombre"] = ""
        with pytest.raises(HTTPException) as exc:
            self._registrar_body(body)
        assert exc.value.status_code == 400

    def test_sin_apellido_lanza_400(self):
        body = _body_registro_completo()
        body["apellido"] = ""
        with pytest.raises(HTTPException) as exc:
            self._registrar_body(body)
        assert exc.value.status_code == 400

    def test_correo_formato_invalido_lanza_400(self):
        body = _body_registro_completo()
        body["correo"] = "no-es-un-correo"
        with pytest.raises(HTTPException) as exc:
            self._registrar_body(body)
        assert exc.value.status_code == 400
        assert "correo" in exc.value.detail.lower()

    def test_correo_sin_dominio_lanza_400(self):
        body = _body_registro_completo()
        body["correo"] = "usuario@"
        with pytest.raises(HTTPException) as exc:
            self._registrar_body(body)
        assert exc.value.status_code == 400

    def test_sin_fecha_nacimiento_lanza_400(self):
        body = _body_registro_completo()
        body["fecha_nacimiento"] = None
        with pytest.raises(HTTPException) as exc:
            self._registrar_body(body)
        assert exc.value.status_code == 400

    def test_sin_dni_lanza_400(self):
        body = _body_registro_completo()
        body["dni"] = None
        with pytest.raises(HTTPException) as exc:
            self._registrar_body(body)
        assert exc.value.status_code == 400
        assert "DNI" in exc.value.detail or "dni" in exc.value.detail.lower()


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 6 — CONTROLADOR: registrar_por_empleado — correo duplicado
# ═══════════════════════════════════════════════════════════════════

class TestControladorRegistrarClienteDuplicado:

    def test_correo_duplicado_lanza_409(self):
        """Si el correo ya existe → 409 Conflict."""
        conn, _ = _mock_conn()

        with patch("controllers.cliente_controller.get_connection", return_value=conn), \
             patch("models.usuario.existe_por_correo", return_value=True):

            with pytest.raises(HTTPException) as exc:
                ClienteController.registrar_por_empleado(
                    _token_empleado(), _body_registro_completo()
                )

        assert exc.value.status_code == 409
        assert "correo" in exc.value.detail.lower()

    def test_correo_duplicado_hace_rollback(self):
        """En conflicto la transacción debe deshacerse."""
        conn, _ = _mock_conn()

        with patch("controllers.cliente_controller.get_connection", return_value=conn), \
             patch("models.usuario.existe_por_correo", return_value=True):

            with pytest.raises(HTTPException):
                ClienteController.registrar_por_empleado(
                    _token_empleado(), _body_registro_completo()
                )

        conn.rollback.assert_called()


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 7 — CONTROLADOR: registrar_por_empleado — error de BD
# ═══════════════════════════════════════════════════════════════════

class TestControladorRegistrarClienteErrorBD:

    def test_error_en_crear_usuario_lanza_500(self):
        """Una excepción genérica en la BD debe devolver 500."""
        conn, _ = _mock_conn()

        with patch("controllers.cliente_controller.get_connection", return_value=conn), \
             patch("models.usuario.existe_por_correo", return_value=False),            \
             patch("models.usuario.crear", side_effect=Exception("BD caida")):

            with pytest.raises(HTTPException) as exc:
                ClienteController.registrar_por_empleado(
                    _token_empleado(), _body_registro_completo()
                )

        assert exc.value.status_code == 500

    def test_error_en_bd_hace_rollback(self):
        """Ante cualquier excepción no-HTTP, debe hacer rollback y cerrar."""
        conn, _ = _mock_conn()

        with patch("controllers.cliente_controller.get_connection", return_value=conn), \
             patch("models.usuario.existe_por_correo", return_value=False),            \
             patch("models.usuario.crear", side_effect=Exception("timeout")):

            with pytest.raises(HTTPException):
                ClienteController.registrar_por_empleado(
                    _token_empleado(), _body_registro_completo()
                )

        conn.rollback.assert_called()
        conn.close.assert_called()

