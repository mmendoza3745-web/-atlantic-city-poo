DROP DATABASE IF EXISTS atlantic_city;
CREATE DATABASE atlantic_city CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE atlantic_city;


CREATE TABLE usuarios (
  id INT AUTO_INCREMENT PRIMARY KEY,
  correo VARCHAR(120) NOT NULL UNIQUE,
  contrasena_hash VARCHAR(255) NOT NULL,
  tipo_usuario ENUM('cliente','empleado','admin') NOT NULL DEFAULT 'cliente',
  estado ENUM('activo','suspendido','inactivo') NOT NULL DEFAULT 'activo',
  ultimo_acceso DATETIME,
  fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP,
  fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_correo (correo),
  INDEX idx_tipo (tipo_usuario),
  INDEX idx_estado (estado)
) ENGINE=InnoDB;

CREATE TABLE clientes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_usuario INT NOT NULL UNIQUE,
  nombre VARCHAR(80) NOT NULL,
  apellido VARCHAR(80) NOT NULL,
  telefono VARCHAR(20),
  direccion VARCHAR(255),
  fecha_nacimiento DATE,
  dni VARCHAR(20) UNIQUE,
  tier ENUM('Bronze','Silver','Gold','Platinum','Elite') DEFAULT 'Bronze',
  xp_total INT DEFAULT 0,
  xp_para_siguiente INT DEFAULT 1000,
  saldo DECIMAL(12,2) DEFAULT 0.00,
  saldo_bloqueado DECIMAL(12,2) DEFAULT 0.00,
  preferencias_juego JSON,
  preferencias_promocionales JSON,
  ultima_actividad DATETIME,
  notas TEXT,
  fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_usuario) REFERENCES usuarios(id) ON DELETE CASCADE,
  INDEX idx_tier (tier),
  INDEX idx_saldo (saldo)
) ENGINE=InnoDB;

CREATE TABLE empleados (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_usuario INT NOT NULL UNIQUE,
  nombre VARCHAR(80) NOT NULL,
  apellido VARCHAR(80) NOT NULL,
  cargo VARCHAR(60) NOT NULL,
  departamento VARCHAR(60),
  telefono VARCHAR(20),
  fecha_contratacion DATE,
  activo BOOLEAN DEFAULT TRUE,
  permisos JSON,
  fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_usuario) REFERENCES usuarios(id) ON DELETE CASCADE,
  INDEX idx_cargo (cargo),
  INDEX idx_activo (activo)
) ENGINE=InnoDB;

CREATE TABLE visitas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_usuario INT NOT NULL,
  tipo_usuario ENUM('cliente','empleado','admin') NOT NULL,
  ip_address VARCHAR(45),
  user_agent VARCHAR(255),
  dispositivo VARCHAR(50),
  navegador VARCHAR(50),
  sistema_operativo VARCHAR(50),
  fecha_entrada DATETIME DEFAULT CURRENT_TIMESTAMP,
  fecha_salida DATETIME,
  duracion_segundos INT,
  pagina_ultima VARCHAR(100),
  token_sesion VARCHAR(500),
  FOREIGN KEY (id_usuario) REFERENCES usuarios(id) ON DELETE CASCADE,
  INDEX idx_usuario  (id_usuario),
  INDEX idx_fecha    (fecha_entrada),
  INDEX idx_tipo     (tipo_usuario),
  -- Índice compuesto: acelera queries filtradas por tipo + rango de fecha
  INDEX idx_tipo_fecha (tipo_usuario, fecha_entrada)
) ENGINE=InnoDB;

CREATE TABLE juegos (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  categoria ENUM('slots','ruleta','blackjack','poker','baccarat','craps','otro') NOT NULL,
  descripcion TEXT,
  min_apuesta DECIMAL(10,2) DEFAULT 1.00,
  max_apuesta DECIMAL(12,2) DEFAULT 10000.00,
  win_rate DECIMAL(5,2) DEFAULT 96.50,
  volatilidad ENUM('baja','media','alta') DEFAULT 'media',
  imagen_url VARCHAR(255),
  estado ENUM('activo','mantenimiento','inactivo') DEFAULT 'activo',
  fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_categoria (categoria),
  INDEX idx_estado (estado)
) ENGINE=InnoDB;

CREATE TABLE promociones (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(120) NOT NULL,
  descripcion TEXT,
  tipo ENUM('bono_porcentaje','apuesta_gratis','cashback','tiradas_gratis','deposito_duplicado','torneo') NOT NULL,
  valor DECIMAL(10,4) DEFAULT 0.0000,
  min_apuesta DECIMAL(10,2) DEFAULT 0.00,
  max_beneficio DECIMAL(12,2) DEFAULT 999999.00,
  fecha_inicio DATETIME NOT NULL,
  fecha_fin DATETIME NOT NULL,
  usos_maximos INT DEFAULT 1,
  usos_actuales INT DEFAULT 0,
  requisito_xp INT DEFAULT 0,
  tier_objetivo ENUM('Bronze','Silver','Gold','Platinum','Elite') DEFAULT 'Bronze',
  estado ENUM('activa','pausada','expirada','agotada') DEFAULT 'activa',
  creado_por INT,
  fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (creado_por) REFERENCES usuarios(id) ON DELETE SET NULL,
  INDEX idx_estado (estado),
  INDEX idx_fechas (fecha_inicio, fecha_fin),
  INDEX idx_tier (tier_objetivo)
) ENGINE=InnoDB;

CREATE TABLE cliente_promociones (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_cliente INT NOT NULL,
  id_promocion INT NOT NULL,
  usos_disponibles INT DEFAULT 1,
  usos_realizados INT DEFAULT 0,
  fecha_asignacion DATETIME DEFAULT CURRENT_TIMESTAMP,
  fecha_uso_ultimo DATETIME,
  estado ENUM('activa','usada','expirada') DEFAULT 'activa',
  UNIQUE KEY unique_cliente_promo (id_cliente, id_promocion),
  FOREIGN KEY (id_cliente) REFERENCES clientes(id) ON DELETE CASCADE,
  FOREIGN KEY (id_promocion) REFERENCES promociones(id) ON DELETE CASCADE,
  INDEX idx_cliente (id_cliente),
  INDEX idx_estado (estado)
) ENGINE=InnoDB;

CREATE TABLE apuestas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_cliente INT NOT NULL,
  id_juego INT NOT NULL,
  monto DECIMAL(12,2) NOT NULL,
  monto_cubierto_promo DECIMAL(12,2) DEFAULT 0.00,
  estado ENUM('pendiente','jugando','finalizada','cancelada','disputa') DEFAULT 'pendiente',
  resultado ENUM('pendiente','ganada','perdida','empate','nula') DEFAULT 'pendiente',
  detalle_juego JSON,
  fecha_apuesta DATETIME DEFAULT CURRENT_TIMESTAMP,
  fecha_finalizacion DATETIME,
  id_promocion_aplicada INT,
  FOREIGN KEY (id_cliente) REFERENCES clientes(id) ON DELETE CASCADE,
  FOREIGN KEY (id_juego) REFERENCES juegos(id) ON DELETE RESTRICT,
  FOREIGN KEY (id_promocion_aplicada) REFERENCES promociones(id) ON DELETE SET NULL,
  INDEX idx_cliente (id_cliente),
  INDEX idx_estado (estado),
  INDEX idx_fecha (fecha_apuesta)
) ENGINE=InnoDB;

CREATE TABLE premios (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_apuesta INT NOT NULL UNIQUE,
  id_cliente INT NOT NULL,
  monto_premio DECIMAL(12,2) NOT NULL,
  tipo_premio ENUM('dinero','bono','puntos','tiradas_gratis','fisico') DEFAULT 'dinero',
  multiplicador DECIMAL(6,2) DEFAULT 1.00,
  descripcion VARCHAR(255),
  bono_extra DECIMAL(12,2) DEFAULT 0.00,
  id_promocion_bono INT,
  fecha_premio DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_apuesta) REFERENCES apuestas(id) ON DELETE CASCADE,
  FOREIGN KEY (id_cliente) REFERENCES clientes(id) ON DELETE CASCADE,
  FOREIGN KEY (id_promocion_bono) REFERENCES promociones(id) ON DELETE SET NULL,
  INDEX idx_cliente (id_cliente),
  INDEX idx_fecha (fecha_premio)
) ENGINE=InnoDB;

CREATE TABLE movimientos (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_cliente INT NOT NULL,
  tipo ENUM('apuesta','premio','recarga','retiro','bono','ajuste',
            'reversion','cashback','premio_torneo') NOT NULL,
  detalle VARCHAR(255) NOT NULL,
  monto DECIMAL(12,2) NOT NULL,
  saldo_anterior DECIMAL(12,2) NOT NULL,
  saldo_resultante DECIMAL(12,2) NOT NULL,
  id_apuesta INT,
  id_pago INT,
  id_referencia INT,
  fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_cliente) REFERENCES clientes(id) ON DELETE CASCADE,
  FOREIGN KEY (id_apuesta) REFERENCES apuestas(id) ON DELETE SET NULL,
  INDEX idx_cliente (id_cliente),
  INDEX idx_tipo (tipo),
  INDEX idx_fecha (fecha)
) ENGINE=InnoDB;

CREATE TABLE pagos (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_cliente INT NOT NULL,
  tipo ENUM('recarga','retiro') NOT NULL,
  metodo ENUM('tarjeta','transferencia','yape','plin','paypal','cripto','efectivo') NOT NULL,
  monto DECIMAL(12,2) NOT NULL,
  comision DECIMAL(10,2) DEFAULT 0.00,
  estado ENUM('pendiente','procesando','completado','rechazado','cancelado','disputa') DEFAULT 'pendiente',
  referencia_transaccion VARCHAR(100),
  datos_pago JSON,
  procesado_por INT,
  fecha_solicitud DATETIME DEFAULT CURRENT_TIMESTAMP,
  fecha_procesamiento DATETIME,
  FOREIGN KEY (id_cliente) REFERENCES clientes(id) ON DELETE CASCADE,
  FOREIGN KEY (procesado_por) REFERENCES empleados(id) ON DELETE SET NULL,
  INDEX idx_cliente (id_cliente),
  INDEX idx_estado (estado),
  INDEX idx_fecha (fecha_solicitud)
) ENGINE=InnoDB;

CREATE TABLE reclamos (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_cliente INT NOT NULL,
  codigo VARCHAR(20) UNIQUE,
  motivo ENUM('Problema con pago/retiro','Apuesta no registrada correctamente','Promocion no aplicada','Error en premio','Cuenta suspendida','Otro') NOT NULL,
  descripcion TEXT NOT NULL,
  estado ENUM('pendiente','proceso','resuelto','rechazado','escalado') DEFAULT 'pendiente',
  prioridad ENUM('baja','media','alta','critica') DEFAULT 'media',
  respuesta_empleado TEXT,
  id_empleado_asignado INT,
  fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
  fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  fecha_cierre DATETIME,
  FOREIGN KEY (id_cliente) REFERENCES clientes(id) ON DELETE CASCADE,
  FOREIGN KEY (id_empleado_asignado) REFERENCES empleados(id) ON DELETE SET NULL,
  INDEX idx_cliente (id_cliente),
  INDEX idx_estado (estado),
  INDEX idx_empleado (id_empleado_asignado),
  INDEX idx_fecha (fecha_creacion)
) ENGINE=InnoDB;

CREATE TABLE comunicaciones (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_cliente INT NOT NULL,
  tipo ENUM('bienvenida','recordatorio','promocion','notificacion','reactivacion','otro') NOT NULL,
  canal ENUM('email','sms','push','sistema') DEFAULT 'sistema',
  asunto VARCHAR(150) NOT NULL,
  mensaje TEXT NOT NULL,
  id_promocion_relacionada INT,
  estado ENUM('enviada','leida','fallida') DEFAULT 'enviada',
  fecha_envio DATETIME DEFAULT CURRENT_TIMESTAMP,
  fecha_lectura DATETIME,
  FOREIGN KEY (id_cliente) REFERENCES clientes(id) ON DELETE CASCADE,
  FOREIGN KEY (id_promocion_relacionada) REFERENCES promociones(id) ON DELETE SET NULL,
  INDEX idx_cliente (id_cliente),
  INDEX idx_tipo (tipo),
  INDEX idx_fecha (fecha_envio)
) ENGINE=InnoDB;

CREATE TABLE configuraciones (
  clave VARCHAR(50) PRIMARY KEY,
  valor TEXT,
  descripcion VARCHAR(255),
  fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE torneo_participaciones (
  id                   INT AUTO_INCREMENT PRIMARY KEY,
  id_promocion         INT           NOT NULL,
  id_cliente           INT           NOT NULL,
  monto_total_apostado DECIMAL(14,2) NOT NULL DEFAULT 0.00,
  apuestas_count       INT           NOT NULL DEFAULT 0,
  fecha_ultima_apuesta DATETIME,
  UNIQUE KEY uq_torneo_cliente (id_promocion, id_cliente),
  FOREIGN KEY (id_promocion) REFERENCES promociones(id) ON DELETE CASCADE,
  FOREIGN KEY (id_cliente)   REFERENCES clientes(id)   ON DELETE CASCADE,
  INDEX idx_torneo    (id_promocion),
  INDEX idx_monto_asc (id_promocion, monto_total_apostado DESC)
) ENGINE=InnoDB;

CREATE TABLE promocion_sugerencias_log (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  id_cliente     INT          NOT NULL,
  id_promocion   INT          NOT NULL,
  puntaje        INT          NOT NULL DEFAULT 0,
  motivo         VARCHAR(120),
  fecha_sugerida DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_cliente)   REFERENCES clientes(id)    ON DELETE CASCADE,
  FOREIGN KEY (id_promocion) REFERENCES promociones(id) ON DELETE CASCADE,
  INDEX idx_cliente   (id_cliente),
  INDEX idx_promocion (id_promocion),
  INDEX idx_fecha     (fecha_sugerida)
) ENGINE=InnoDB;

CREATE TABLE cliente_segmentacion (
  id                  INT AUTO_INCREMENT PRIMARY KEY,
  id_cliente          INT           NOT NULL,
  total_visitas       INT           NOT NULL DEFAULT 0,
  gasto_acumulado     DECIMAL(14,2) NOT NULL DEFAULT 0.00,
  segmento_frecuencia ENUM('Frecuente','Regular','Ocasional')       NOT NULL,
  segmento_gasto      ENUM('Alto gasto','Gasto medio','Bajo gasto') NOT NULL,
  ajustado_manual     BOOLEAN       NOT NULL DEFAULT FALSE,
  ajustado_por        INT           NULL,
  motivo_ajuste       VARCHAR(255)  NULL,
  fecha_calculo       DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_cliente)   REFERENCES clientes(id)  ON DELETE CASCADE,
  FOREIGN KEY (ajustado_por) REFERENCES empleados(id) ON DELETE SET NULL,
  INDEX idx_cliente    (id_cliente),
  INDEX idx_fecha      (id_cliente, fecha_calculo DESC),
  INDEX idx_frec_gasto (segmento_frecuencia, segmento_gasto)
) ENGINE=InnoDB;

-- 3. VISTAS

CREATE VIEW v_clientes_activos AS
SELECT c.id, c.nombre, c.apellido, u.correo, c.tier, c.saldo, c.xp_total,
  COUNT(DISTINCT a.id)                               AS total_apuestas,
  SUM(CASE WHEN a.resultado='ganada' THEN 1 ELSE 0 END) AS apuestas_ganadas,
  COALESCE(SUM(p.monto_premio), 0)                   AS total_premios,
  MAX(a.fecha_apuesta)                               AS ultima_apuesta,
  COUNT(DISTINCT r.id)                               AS total_reclamos
FROM clientes c
JOIN usuarios u ON c.id_usuario = u.id
LEFT JOIN apuestas a ON c.id = a.id_cliente AND a.estado = 'finalizada'
LEFT JOIN premios p ON a.id = p.id_apuesta
LEFT JOIN reclamos r ON c.id = r.id_cliente
WHERE u.estado = 'activo'
GROUP BY c.id, c.nombre, c.apellido, u.correo, c.tier, c.saldo, c.xp_total;

CREATE VIEW v_movimientos_cliente AS
SELECT m.*, c.nombre, c.apellido, c.tier,
  CASE m.tipo
    WHEN 'apuesta'       THEN 'Apuesta realizada'
    WHEN 'premio'        THEN 'Premio ganado'
    WHEN 'recarga'       THEN 'Recarga de saldo'
    WHEN 'retiro'        THEN 'Retiro de saldo'
    WHEN 'bono'          THEN 'Bono aplicado'
    WHEN 'cashback'      THEN 'Cashback semanal'
    WHEN 'premio_torneo' THEN 'Premio de torneo'
    ELSE m.tipo
  END AS tipo_descripcion
FROM movimientos m
JOIN clientes c ON m.id_cliente = c.id;

CREATE VIEW v_reclamos_completo AS
SELECT r.*,
  CONCAT(c.nombre,' ',c.apellido) AS cliente_nombre,
  u.correo                        AS cliente_correo,
  CONCAT(e.nombre,' ',e.apellido) AS empleado_nombre
FROM reclamos r
JOIN clientes  c ON r.id_cliente          = c.id
JOIN usuarios  u ON c.id_usuario          = u.id
LEFT JOIN empleados e ON r.id_empleado_asignado = e.id;

CREATE VIEW v_efectividad_promociones AS
SELECT
  p.id, p.nombre, p.tipo, p.tier_objetivo, p.estado,
  p.fecha_inicio, p.fecha_fin, p.max_beneficio,
  COUNT(DISTINCT cp.id)                AS total_asignaciones,
  COALESCE(SUM(cp.usos_realizados),0)  AS total_usos,
  ROUND(COALESCE(SUM(cp.usos_realizados),0)*100.0/NULLIF(COUNT(DISTINCT cp.id),0),2) AS tasa_uso_pct,
  COUNT(DISTINCT sl.id)                AS total_sugeridas,
  COUNT(DISTINCT CASE
    WHEN sl.id IS NOT NULL AND cp2.usos_realizados>0 AND cp2.fecha_uso_ultimo>=sl.fecha_sugerida
    THEN sl.id_cliente END)            AS sugerencias_convertidas,
  ROUND(COUNT(DISTINCT CASE
    WHEN sl.id IS NOT NULL AND cp2.usos_realizados>0 AND cp2.fecha_uso_ultimo>=sl.fecha_sugerida
    THEN sl.id_cliente END)*100.0/NULLIF(COUNT(DISTINCT sl.id),0),2) AS tasa_conversion_pct,
  COALESCE((SELECT SUM(ABS(m.monto)) FROM movimientos m JOIN apuestas a ON m.id_apuesta=a.id
    WHERE a.id_promocion_aplicada=p.id AND m.tipo IN('bono','cashback','premio_torneo')),0) AS costo_estimado,
  COALESCE((SELECT SUM(a2.monto) FROM apuestas a2
    WHERE a2.id_promocion_aplicada=p.id AND a2.estado='finalizada'),0) AS apuestas_generadas
FROM promociones p
LEFT JOIN cliente_promociones       cp  ON cp.id_promocion  = p.id
LEFT JOIN promocion_sugerencias_log sl  ON sl.id_promocion  = p.id
LEFT JOIN cliente_promociones       cp2 ON cp2.id_promocion = p.id AND cp2.id_cliente = sl.id_cliente
GROUP BY p.id, p.nombre, p.tipo, p.tier_objetivo, p.estado, p.fecha_inicio, p.fecha_fin, p.max_beneficio;

CREATE VIEW v_segmentacion_actual AS
SELECT cs.*, CONCAT(c.nombre,' ',c.apellido) AS cliente_nombre,
  c.tier, u.correo, CONCAT(e.nombre,' ',e.apellido) AS ajustado_por_nombre
FROM cliente_segmentacion cs
JOIN clientes  c ON cs.id_cliente  = c.id
JOIN usuarios  u ON c.id_usuario   = u.id
LEFT JOIN empleados e ON cs.ajustado_por = e.id
WHERE cs.fecha_calculo = (
  SELECT MAX(cs2.fecha_calculo) FROM cliente_segmentacion cs2 WHERE cs2.id_cliente = cs.id_cliente
)
ORDER BY cs.gasto_acumulado DESC;

-- 4. PROCEDIMIENTOS ALMACENADOS

DELIMITER //
CREATE PROCEDURE sp_procesar_apuesta(
  IN p_id_cliente INT, IN p_id_juego INT, IN p_monto DECIMAL(12,2),
  IN p_id_promocion INT, IN p_resultado ENUM('ganada','perdida'),
  IN p_multiplicador DECIMAL(6,2), IN p_monto_premio DECIMAL(12,2))
BEGIN
  DECLARE v_saldo_actual DECIMAL(12,2);
  DECLARE v_saldo_nuevo  DECIMAL(12,2);
  DECLARE v_id_apuesta   INT;
  DECLARE v_monto_cubierto DECIMAL(12,2) DEFAULT 0.00;
  START TRANSACTION;
  SELECT saldo INTO v_saldo_actual FROM clientes WHERE id = p_id_cliente FOR UPDATE;
  IF p_id_promocion IS NOT NULL THEN
    SELECT valor INTO v_monto_cubierto FROM promociones WHERE id=p_id_promocion AND tipo='apuesta_gratis';
    IF v_monto_cubierto > 0 AND v_monto_cubierto >= p_monto THEN SET v_monto_cubierto = p_monto; END IF;
  END IF;
  IF v_saldo_actual < (p_monto - v_monto_cubierto) THEN
    ROLLBACK; SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Saldo insuficiente';
  END IF;
  SET v_saldo_nuevo = v_saldo_actual - (p_monto - v_monto_cubierto);
  UPDATE clientes SET saldo = v_saldo_nuevo WHERE id = p_id_cliente;
  INSERT INTO movimientos (id_cliente,tipo,detalle,monto,saldo_anterior,saldo_resultante,id_referencia)
  VALUES (p_id_cliente,'apuesta',CONCAT('Apuesta en juego ID ',p_id_juego),-(p_monto-v_monto_cubierto),v_saldo_actual,v_saldo_nuevo,p_id_juego);
  INSERT INTO apuestas (id_cliente,id_juego,monto,monto_cubierto_promo,estado,resultado,id_promocion_aplicada,fecha_finalizacion)
  VALUES (p_id_cliente,p_id_juego,p_monto,v_monto_cubierto,'finalizada',p_resultado,p_id_promocion,NOW());
  SET v_id_apuesta = LAST_INSERT_ID();
  IF p_resultado = 'ganada' AND p_monto_premio > 0 THEN
    SET v_saldo_actual = v_saldo_nuevo;
    SET v_saldo_nuevo  = v_saldo_nuevo + p_monto_premio;
    UPDATE clientes SET saldo=v_saldo_nuevo, xp_total=xp_total+50 WHERE id=p_id_cliente;
    INSERT INTO premios (id_apuesta,id_cliente,monto_premio,tipo_premio,multiplicador,descripcion)
    VALUES (v_id_apuesta,p_id_cliente,p_monto_premio,'dinero',p_multiplicador,CONCAT('Premio en juego ID ',p_id_juego));
    INSERT INTO movimientos (id_cliente,tipo,detalle,monto,saldo_anterior,saldo_resultante,id_apuesta)
    VALUES (p_id_cliente,'premio',CONCAT('Premio ganado en juego ID ',p_id_juego),p_monto_premio,v_saldo_actual,v_saldo_nuevo,v_id_apuesta);
  ELSE
    UPDATE clientes SET xp_total=xp_total+10 WHERE id=p_id_cliente;
  END IF;
  IF p_id_promocion IS NOT NULL THEN
    UPDATE cliente_promociones
    SET usos_realizados=usos_realizados+1, usos_disponibles=usos_disponibles-1,
        fecha_uso_ultimo=NOW(),
        estado=CASE WHEN usos_disponibles<=1 THEN 'usada' ELSE 'activa' END
    WHERE id_cliente=p_id_cliente AND id_promocion=p_id_promocion;
  END IF;
  COMMIT;
  SELECT v_id_apuesta AS id_apuesta, v_saldo_nuevo AS saldo_final;
END //

CREATE PROCEDURE sp_procesar_recarga(
  IN p_id_cliente INT, IN p_monto DECIMAL(12,2),
  IN p_metodo VARCHAR(20), IN p_referencia VARCHAR(100))
BEGIN
  DECLARE v_saldo_actual DECIMAL(12,2);
  DECLARE v_saldo_nuevo  DECIMAL(12,2);
  DECLARE v_id_pago      INT;
  START TRANSACTION;
  SELECT saldo INTO v_saldo_actual FROM clientes WHERE id=p_id_cliente FOR UPDATE;
  SET v_saldo_nuevo = v_saldo_actual + p_monto;
  UPDATE clientes SET saldo=v_saldo_nuevo WHERE id=p_id_cliente;
  INSERT INTO pagos (id_cliente,tipo,metodo,monto,estado,referencia_transaccion,fecha_procesamiento)
  VALUES (p_id_cliente,'recarga',p_metodo,p_monto,'completado',p_referencia,NOW());
  SET v_id_pago = LAST_INSERT_ID();
  INSERT INTO movimientos (id_cliente,tipo,detalle,monto,saldo_anterior,saldo_resultante,id_pago)
  VALUES (p_id_cliente,'recarga',CONCAT('Recarga vía ',p_metodo),p_monto,v_saldo_actual,v_saldo_nuevo,v_id_pago);
  COMMIT;
  SELECT v_saldo_nuevo AS saldo_final, v_id_pago AS id_pago;
END //

CREATE PROCEDURE sp_procesar_retiro(
  IN p_id_cliente INT, IN p_monto DECIMAL(12,2), IN p_metodo VARCHAR(20))
BEGIN
  DECLARE v_saldo_actual DECIMAL(12,2);
  DECLARE v_saldo_nuevo  DECIMAL(12,2);
  DECLARE v_minimo       DECIMAL(12,2);
  DECLARE v_id_pago      INT;
  SELECT valor INTO v_minimo FROM configuraciones WHERE clave='minimo_retiro';
  IF p_monto < v_minimo THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Monto inferior al mínimo de retiro'; END IF;
  START TRANSACTION;
  SELECT saldo INTO v_saldo_actual FROM clientes WHERE id=p_id_cliente FOR UPDATE;
  IF v_saldo_actual < p_monto THEN ROLLBACK; SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Saldo insuficiente'; END IF;
  SET v_saldo_nuevo = v_saldo_actual - p_monto;
  UPDATE clientes SET saldo=v_saldo_nuevo WHERE id=p_id_cliente;
  INSERT INTO pagos (id_cliente,tipo,metodo,monto,estado) VALUES (p_id_cliente,'retiro',p_metodo,p_monto,'pendiente');
  SET v_id_pago = LAST_INSERT_ID();
  INSERT INTO movimientos (id_cliente,tipo,detalle,monto,saldo_anterior,saldo_resultante,id_pago)
  VALUES (p_id_cliente,'retiro',CONCAT('Solicitud de retiro vía ',p_metodo),-p_monto,v_saldo_actual,v_saldo_nuevo,v_id_pago);
  COMMIT;
  SELECT v_saldo_nuevo AS saldo_final, v_id_pago AS id_pago;
END //
DELIMITER ;
