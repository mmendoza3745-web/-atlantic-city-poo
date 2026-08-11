"""
Pruebas integrales — Buscar Cliente
=====================================
Cubren dos capas:
  · Modelo  (models/cliente.py)      — obtener_por_id, obtener_por_correo, existe_por_id, listar
  · Controlador (controllers/cliente_controller.py) — obtener, listar

Patrón: pytest + unittest.mock (sin BD real, sin servidor levantado).
"""

import pytest
from unittest.mock import MagicMock, patch
from fastapi import HTTPException

import models.cliente as Cliente
from controllers.cliente_controller import ClienteController


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 1 — MODELO: obtener_por_id
# ═══════════════════════════════════════════════════════════════════

class TestModeloObtenerPorId:

    def _fila_cliente(self, id=1):
        return {
            "id": id, "nombre": "Juan", "apellido": "Perez",
            "telefono": "099123456", "tier": "Bronze", "saldo": 1000.0,
            "saldo_bloqueado": 0.0, "xp_total": 0, "dni": "12345678",
            "fecha_nacimiento": "1990-05-15", "notas": None,
            "correo": "juan.perez@ejemplo.com", "estado": "activo",
        }

    def test_cliente_existente_retorna_dict(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([self._fila_cliente()], None)
            resultado = Cliente.obtener_por_id(1)
        assert resultado is not None
        assert resultado["id"] == 1

    def test_cliente_existente_tiene_campos_requeridos(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([self._fila_cliente()], None)
            resultado = Cliente.obtener_por_id(1)
        for campo in ("id", "nombre", "apellido", "correo", "estado", "saldo", "tier"):
            assert campo in resultado, f"Falta el campo: {campo}"

    def test_cliente_inexistente_retorna_none(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            resultado = Cliente.obtener_por_id(9999)
        assert resultado is None

    def test_query_usa_id_correcto(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Cliente.obtener_por_id(42)
        params = mock_exec.call_args[0][1]
        assert params[0] == 42

    def test_query_hace_join_con_usuarios(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Cliente.obtener_por_id(1)
        sql = mock_exec.call_args[0][0]
        assert "JOIN usuarios" in sql


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 2 — MODELO: obtener_por_correo
# ═══════════════════════════════════════════════════════════════════

class TestModeloObtenerPorCorreo:

    def _fila(self):
        return {
            "id": 3, "nombre": "Ana", "apellido": "Garcia",
            "correo": "ana.garcia@casino.com", "estado": "activo",
            "tier": "Silver", "saldo": 2500.0, "xp_total": 1200,
        }

    def test_correo_existente_retorna_dict(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([self._fila()], None)
            resultado = Cliente.obtener_por_correo("ana.garcia@casino.com")
        assert resultado is not None
        assert resultado["correo"] == "ana.garcia@casino.com"

    def test_correo_inexistente_retorna_none(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            resultado = Cliente.obtener_por_correo("noexiste@test.com")
        assert resultado is None

    def test_query_usa_correo_como_parametro(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Cliente.obtener_por_correo("test@test.com")
        params = mock_exec.call_args[0][1]
        assert params[0] == "test@test.com"


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 3 — MODELO: existe_por_id
# ═══════════════════════════════════════════════════════════════════

class TestModeloExistePorId:

    def test_cliente_existente_retorna_true(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([{"id": 1}], None)
            assert Cliente.existe_por_id(1) is True

    def test_cliente_inexistente_retorna_false(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            assert Cliente.existe_por_id(99) is False


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 4 — MODELO: listar con filtros
# ═══════════════════════════════════════════════════════════════════

class TestModeloListarClientes:

    def _filas_sample(self):
        return [
            {"id": 1, "nombre": "Juan", "apellido": "Perez",
             "correo": "juan@test.com", "tier": "Bronze", "saldo": 1000.0},
            {"id": 2, "nombre": "Maria", "apellido": "Lopez",
             "correo": "maria@test.com", "tier": "Silver", "saldo": 2500.0},
        ]

    def test_listar_sin_filtros_retorna_lista(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = (self._filas_sample(), None)
            resultado = Cliente.listar()
        assert isinstance(resultado, list)
        assert len(resultado) == 2

    def test_listar_retorna_lista_vacia_si_no_hay_clientes(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            resultado = Cliente.listar()
        assert resultado == []

    def test_listar_con_filtro_tier(self):
        """Cuando se pasa tier, la query debe incluirlo como parámetro."""
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Cliente.listar(tier="Gold")
        sql, params = mock_exec.call_args[0]
        assert "tier" in sql.lower()
        assert "Gold" in params

    def test_listar_con_busqueda_usa_like(self):
        """Filtro de búsqueda debe agregar cláusulas LIKE."""
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Cliente.listar(busqueda="Juan")
        sql, params = mock_exec.call_args[0]
        assert "LIKE" in sql
        assert any("Juan" in str(p) for p in params)

    def test_listar_con_busqueda_busca_en_nombre_apellido_correo(self):
        """La búsqueda LIKE debe aplicarse a nombre, apellido y correo."""
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Cliente.listar(busqueda="test")
        sql, params = mock_exec.call_args[0]
        # Tres ocurrencias de %test% (nombre, apellido, correo)
        coincidencias = [p for p in params if "test" in str(p)]
        assert len(coincidencias) == 3

    def test_listar_respeta_limite(self):
        """El valor de limite debe aparecer en la query SQL."""
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Cliente.listar(limite=10)
        sql = mock_exec.call_args[0][0]
        assert "LIMIT 10" in sql

    def test_listar_respeta_offset(self):
        """El valor de offset debe aparecer en la query SQL."""
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Cliente.listar(limite=10, offset=20)
        sql = mock_exec.call_args[0][0]
        assert "OFFSET 20" in sql

    def test_listar_limite_no_numerico_usa_default(self):
        """Si límite no es dígito, usa 50 como fallback."""
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Cliente.listar(limite="abc")
        sql = mock_exec.call_args[0][0]
        assert "LIMIT 50" in sql


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 5 — CONTROLADOR: obtener (buscar por id)
# ═══════════════════════════════════════════════════════════════════

class TestControladorObtenerCliente:

    def _fila(self, id=1):
        return {
            "id": id, "nombre": "Juan", "apellido": "Perez",
            "correo": "juan@test.com", "estado": "activo",
            "tier": "Bronze", "saldo": 1000.0, "xp_total": 0,
        }

    def test_cliente_existente_retorna_datos(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([self._fila(1)], None)
            resultado = ClienteController.obtener(1)
        assert resultado["id"] == 1
        assert resultado["nombre"] == "Juan"

    def test_cliente_inexistente_lanza_404(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            with pytest.raises(HTTPException) as exc:
                ClienteController.obtener(9999)
        assert exc.value.status_code == 404

    def test_mensaje_404_menciona_cliente(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            with pytest.raises(HTTPException) as exc:
                ClienteController.obtener(9999)
        assert "cliente" in exc.value.detail.lower()

    def test_cliente_diferente_id_retorna_el_correcto(self):
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([self._fila(7)], None)
            resultado = ClienteController.obtener(7)
        assert resultado["id"] == 7


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 6 — CONTROLADOR: listar (buscar con filtros desde request)
# ═══════════════════════════════════════════════════════════════════

class TestControladorListarClientes:

    def _request_con_params(self, params: dict):
        """Simula request con query params."""
        request = MagicMock()
        request.query_params = params
        return request

    def test_listar_sin_filtros_llama_modelo(self):
        request = self._request_con_params({})
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            resultado = ClienteController.listar(request)
        assert isinstance(resultado, list)

    def test_listar_pasa_tier_al_modelo(self):
        request = self._request_con_params({"tier": "Gold"})
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            ClienteController.listar(request)
        sql, params = mock_exec.call_args[0]
        assert "Gold" in params

    def test_listar_pasa_busqueda_al_modelo(self):
        request = self._request_con_params({"busqueda": "Maria"})
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            ClienteController.listar(request)
        sql, params = mock_exec.call_args[0]
        assert any("Maria" in str(p) for p in params)

    def test_listar_retorna_multiples_clientes(self):
        filas = [
            {"id": 1, "nombre": "Juan", "correo": "j@t.com", "tier": "Bronze"},
            {"id": 2, "nombre": "Ana",  "correo": "a@t.com", "tier": "Silver"},
            {"id": 3, "nombre": "Luis", "correo": "l@t.com", "tier": "Gold"},
        ]
        request = self._request_con_params({})
        with patch("models.cliente.execute") as mock_exec:
            mock_exec.return_value = (filas, None)
            resultado = ClienteController.listar(request)
        assert len(resultado) == 3