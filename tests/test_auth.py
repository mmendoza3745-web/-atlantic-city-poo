import pytest
from unittest.mock import MagicMock, patch
from fastapi import HTTPException

import models.usuario as Usuario
from controllers.auth_controller import AuthController


# ═══════════════════════════════════════════════════════════════════
# FIXTURES COMPARTIDAS
# ═══════════════════════════════════════════════════════════════════

def _usuario_bd(**overrides):
    """Fila que devolvería buscar_para_login (JOIN usuarios+clientes+empleados)."""
    base = {
        "id": 1,
        "correo": "carlos.ramos@gmail.com",
        "tipo_usuario": "cliente",
        "contrasena_hash": "hash_guardado",
        "estado": "activo",
        "id_cliente": 10,
        "nombre": "Carlos",
        "apellido": "Ramos",
        "tier": "Bronze",
        "saldo": 1000.0,
        "xp_total": 0,
        "id_empleado": None,
        "cargo": None,
        "departamento": None,
    }
    base.update(overrides)
    return base


def _body_login(correo="carlos.ramos@gmail.com", contrasena="Segura123"):
    return {"correo": correo, "contrasena": contrasena}


def _mock_request():
    """Request simulada con headers y client.host para el registro de visita."""
    request = MagicMock()
    request.headers.get.side_effect = lambda k, default=None: {
        "x-forwarded-for": None,
        "user-agent": "Mozilla/5.0",
    }.get(k, default)
    request.client.host = "127.0.0.1"
    return request


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 1 — MODELO: UsuarioModel.buscar_para_login
# ═══════════════════════════════════════════════════════════════════

class TestModeloBuscarParaLogin:

    def test_usuario_existente_retorna_dict(self):
        with patch("models.usuario.execute") as mock_exec:
            mock_exec.return_value = ([_usuario_bd()], None)
            resultado = Usuario.buscar_para_login("carlos.ramos@gmail.com")
        assert resultado is not None
        assert resultado["tipo_usuario"] == "cliente"

    def test_usuario_no_existe_retorna_none(self):
        with patch("models.usuario.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            resultado = Usuario.buscar_para_login("noexiste@test.com")
        assert resultado is None

    def test_query_usa_correo_correcto(self):
        with patch("models.usuario.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Usuario.buscar_para_login("test@test.com")
        params = mock_exec.call_args[0][1]
        assert params[0] == "test@test.com"

    def test_query_filtra_estado_activo(self):
        """El login no debe considerar usuarios suspendidos/inactivos."""
        with patch("models.usuario.execute") as mock_exec:
            mock_exec.return_value = ([], None)
            Usuario.buscar_para_login("test@test.com")
        sql = mock_exec.call_args[0][0]
        assert "estado = 'activo'" in sql


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 2 — CONTROLADOR: AuthController.login — caso feliz
# ═══════════════════════════════════════════════════════════════════

class TestControladorLoginCasoFeliz:

    def _login(self, body=None, usuario_bd=None):
        body = body or _body_login()
        usuario_bd = usuario_bd or _usuario_bd()

        with patch("controllers.auth_controller.Usuario.buscar_para_login", return_value=usuario_bd), \
             patch("controllers.auth_controller.bcrypt.checkpw", return_value=True), \
             patch("controllers.auth_controller.Usuario.actualizar_ultimo_acceso"), \
             patch("controllers.auth_controller.execute"):

            return AuthController.login(body, _mock_request())

    def test_retorna_token(self):
        resultado = self._login()
        assert "token" in resultado
        assert isinstance(resultado["token"], str)

    def test_retorna_datos_de_usuario(self):
        resultado = self._login()
        assert resultado["usuario"]["correo"] == "carlos.ramos@gmail.com"
        assert resultado["usuario"]["tipo_usuario"] == "cliente"

    def test_actualiza_ultimo_acceso(self):
        with patch("controllers.auth_controller.Usuario.buscar_para_login", return_value=_usuario_bd()), \
             patch("controllers.auth_controller.bcrypt.checkpw", return_value=True), \
             patch("controllers.auth_controller.Usuario.actualizar_ultimo_acceso") as mock_ultimo, \
             patch("controllers.auth_controller.execute"):

            AuthController.login(_body_login(), _mock_request())
        mock_ultimo.assert_called_once_with(1)

    def test_registra_visita(self):
        """El login exitoso debe dejar constancia en la tabla visitas."""
        with patch("controllers.auth_controller.Usuario.buscar_para_login", return_value=_usuario_bd()), \
             patch("controllers.auth_controller.bcrypt.checkpw", return_value=True), \
             patch("controllers.auth_controller.Usuario.actualizar_ultimo_acceso"), \
             patch("controllers.auth_controller.execute") as mock_exec:

            AuthController.login(_body_login(), _mock_request())
        sql = mock_exec.call_args[0][0]
        assert "INSERT INTO visitas" in sql


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 3 — CONTROLADOR: AuthController.login — credenciales inválidas
# ═══════════════════════════════════════════════════════════════════

class TestControladorLoginCredencialesInvalidas:

    def test_contrasena_incorrecta_lanza_401(self):
        with patch("controllers.auth_controller.Usuario.buscar_para_login", return_value=_usuario_bd()), \
             patch("controllers.auth_controller.bcrypt.checkpw", return_value=False):

            with pytest.raises(HTTPException) as exc:
                AuthController.login(_body_login(), _mock_request())
        assert exc.value.status_code == 401

    def test_usuario_no_existe_lanza_401(self):
        with patch("controllers.auth_controller.Usuario.buscar_para_login", return_value=None):
            with pytest.raises(HTTPException) as exc:
                AuthController.login(_body_login(), _mock_request())
        assert exc.value.status_code == 401

    def test_usuario_no_existe_no_llama_bcrypt(self):
        """Si el correo no existe, no debe intentar verificar contraseña."""
        with patch("controllers.auth_controller.Usuario.buscar_para_login", return_value=None), \
             patch("controllers.auth_controller.bcrypt.checkpw") as mock_bcrypt:

            with pytest.raises(HTTPException):
                AuthController.login(_body_login(), _mock_request())
        mock_bcrypt.assert_not_called()


# ═══════════════════════════════════════════════════════════════════
# BLOQUE 4 — CONTROLADOR: AuthController.login — validaciones de entrada
# ═══════════════════════════════════════════════════════════════════

class TestControladorLoginValidaciones:

    def test_sin_correo_lanza_400(self):
        with pytest.raises(HTTPException) as exc:
            AuthController.login({"contrasena": "Segura123"}, _mock_request())
        assert exc.value.status_code == 400

    def test_sin_contrasena_lanza_400(self):
        with pytest.raises(HTTPException) as exc:
            AuthController.login({"correo": "test@test.com"}, _mock_request())
        assert exc.value.status_code == 400

    def test_body_vacio_lanza_400(self):
        with pytest.raises(HTTPException) as exc:
            AuthController.login({}, _mock_request())
        assert exc.value.status_code == 400