from config.database import get_connection, execute


class UsuarioModel:

    @staticmethod
    def existe_por_correo(conn, correo: str) -> bool:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id FROM usuarios WHERE correo = %s", (correo,))
        row = cursor.fetchone()
        cursor.close()
        return row is not None

    @staticmethod
    def crear(conn, correo: str, hash_pw: str, tipo: str) -> int:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (correo, contrasena_hash, tipo_usuario) VALUES (%s, %s, %s)",
            (correo, hash_pw, tipo)
        )
        new_id = cursor.lastrowid
        cursor.close()
        return new_id

    @staticmethod
    def obtener_configuracion(conn, clave: str):
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT valor FROM configuraciones WHERE clave = %s", (clave,))
        row = cursor.fetchone()
        cursor.close()
        return row["valor"] if row else None

    @staticmethod
    def buscar_para_login(correo: str):
        rows, _ = execute(
            """SELECT u.*, c.id as id_cliente, c.nombre, c.apellido, c.tier, c.saldo, c.xp_total,
                      e.id as id_empleado, e.cargo, e.departamento
               FROM usuarios u
               LEFT JOIN clientes c ON u.id = c.id_usuario
               LEFT JOIN empleados e ON u.id = e.id_usuario
               WHERE u.correo = %s AND u.estado = 'activo'""",
            (correo,)
        )
        return rows[0] if rows else None

    @staticmethod
    def actualizar_ultimo_acceso(id_usuario: int):
        execute("UPDATE usuarios SET ultimo_acceso = NOW() WHERE id = %s", (id_usuario,))

    @staticmethod
    def perfil_cliente(id_usuario: int):
        rows, _ = execute(
            """SELECT u.id, u.correo, u.tipo_usuario, u.ultimo_acceso, u.fecha_registro,
                      c.id as id_cliente, c.nombre, c.apellido, c.telefono, c.direccion,
                      c.fecha_nacimiento, c.dni, c.tier, c.xp_total, c.xp_para_siguiente, c.saldo,
                      c.preferencias_juego
               FROM usuarios u JOIN clientes c ON u.id = c.id_usuario WHERE u.id = %s""",
            (id_usuario,)
        )
        return rows[0] if rows else None

    @staticmethod
    def perfil_empleado(id_usuario: int):
        rows, _ = execute(
            """SELECT u.id, u.correo, u.tipo_usuario, u.ultimo_acceso, u.fecha_registro,
                      e.id as id_empleado, e.nombre, e.apellido, e.cargo, e.departamento,
                      e.telefono, e.fecha_contratacion, e.permisos
               FROM usuarios u JOIN empleados e ON u.id = e.id_usuario WHERE u.id = %s""",
            (id_usuario,)
        )
        return rows[0] if rows else None

    @staticmethod
    def actualizar_tipo_usuario(conn, id_usuario: int, tipo_usuario: str):
        cursor = conn.cursor()
        cursor.execute("UPDATE usuarios SET tipo_usuario = %s WHERE id = %s", (tipo_usuario, id_usuario))
        cursor.close()

    @staticmethod
    def actualizar_estado(id_usuario: int, estado: str):
        execute("UPDATE usuarios SET estado = %s WHERE id = %s", (estado, id_usuario))

    @staticmethod
    def actualizar_correo(id_usuario: int, correo: str):
        execute("UPDATE usuarios SET correo = %s WHERE id = %s", (correo, id_usuario))


# Compatibilidad con imports existentes
def existe_por_correo(conn, correo):
    return UsuarioModel.existe_por_correo(conn, correo)

def crear(conn, correo, hash_pw, tipo):
    return UsuarioModel.crear(conn, correo, hash_pw, tipo)

def obtener_configuracion(conn, clave):
    return UsuarioModel.obtener_configuracion(conn, clave)

def buscar_para_login(correo):
    return UsuarioModel.buscar_para_login(correo)

def actualizar_ultimo_acceso(id_usuario):
    return UsuarioModel.actualizar_ultimo_acceso(id_usuario)

def perfil_cliente(id_usuario):
    return UsuarioModel.perfil_cliente(id_usuario)

def perfil_empleado(id_usuario):
    return UsuarioModel.perfil_empleado(id_usuario)

def actualizar_tipo_usuario(conn, id_usuario, tipo_usuario):
    return UsuarioModel.actualizar_tipo_usuario(conn, id_usuario, tipo_usuario)

def actualizar_estado(id_usuario, estado):
    return UsuarioModel.actualizar_estado(id_usuario, estado)

def actualizar_correo(id_usuario, correo):
    return UsuarioModel.actualizar_correo(id_usuario, correo)
