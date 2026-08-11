USE atlantic_city;

-- Optimizaciones para inserción masiva
SET FOREIGN_KEY_CHECKS = 0;
SET UNIQUE_CHECKS = 0;
SET AUTOCOMMIT = 0;


INSERT INTO usuarios (correo,contrasena_hash,tipo_usuario,estado,fecha_registro) VALUES
('carlos.ramos@gmail.com',      '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 340 DAY)),
('lucia.fernandez@gmail.com',   '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 310 DAY)),
('miguel.torres@hotmail.com',   '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 280 DAY)),
('valentina.rojas@gmail.com',   '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 250 DAY)),
('jose.medina@outlook.com',     '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','suspendido',DATE_SUB(NOW(),INTERVAL 220 DAY)),
('ana.castillo@gmail.com',      '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 200 DAY)),
('diego.vargas@gmail.com',      '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 180 DAY)),
('camila.suarez@hotmail.com',   '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 150 DAY)),
('fernando.paredes@gmail.com',  '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 120 DAY)),
('daniela.morales@gmail.com',   '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  95 DAY)),
('ricardo.espinoza@outlook.com','$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  70 DAY)),
('paola.guerrero@gmail.com',    '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  50 DAY)),
('alan.chavez@gmail.com',       '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  30 DAY)),
('sofia.delgado@hotmail.com',   '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  15 DAY)),
('bruno.salinas@gmail.com',     '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL   5 DAY)),
('jorge.salazar@gmail.com',     '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 400 DAY)),
('valeria.rios@gmail.com',      '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 260 DAY)),
('cesar.medina@hotmail.com',    '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 190 DAY)),
('paola.chavez@gmail.com',      '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 140 DAY)),
('bruno.aguilar@yahoo.com',     '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','suspendido',DATE_SUB(NOW(),INTERVAL 100 DAY)),
('daniela.reyes@outlook.com',   '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  60 DAY)),
('felipe.navarro@gmail.com',    '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  20 DAY)),
('ines.rodriguez@hotmail.com',  '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','inactivo',  DATE_SUB(NOW(),INTERVAL 500 DAY)),
-- 20 clientes nuevos
('laura.mendez@gmail.com',      '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  10 DAY)),
('kevin.quispe@hotmail.com',    '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  22 DAY)),
('rosa.huanca@gmail.com',       '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','inactivo',  DATE_SUB(NOW(),INTERVAL 600 DAY)),
('carlos.ticona@outlook.com',   '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  45 DAY)),
('andrea.loza@gmail.com',       '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  80 DAY)),
('paul.mamani@gmail.com',       '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 130 DAY)),
('luciana.vidal@hotmail.com',   '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','suspendido',DATE_SUB(NOW(),INTERVAL 200 DAY)),
('sergio.paz@gmail.com',        '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 160 DAY)),
('natalia.condori@gmail.com',   '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 220 DAY)),
('marco.flores@outlook.com',    '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 310 DAY)),
('gabriela.nina@gmail.com',     '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 270 DAY)),
('rodrigo.apaza@gmail.com',     '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 380 DAY)),
('isabel.chura@hotmail.com',    '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 290 DAY)),
('javier.callata@gmail.com',    '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 420 DAY)),
('victoria.yana@gmail.com',     '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 480 DAY)),
('alejandro.cusi@outlook.com',  '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 530 DAY)),
('diana.huanca@gmail.com',      '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL  35 DAY)),
('felix.ari@gmail.com',         '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 110 DAY)),
('milagros.coila@hotmail.com',  '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 240 DAY)),
('thiago.turpo@gmail.com',      '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','cliente','activo',    DATE_SUB(NOW(),INTERVAL 190 DAY));

INSERT INTO clientes (id_usuario,nombre,apellido,telefono,direccion,fecha_nacimiento,dni,tier,xp_total,xp_para_siguiente,saldo,fecha_registro) VALUES
((SELECT id FROM usuarios WHERE correo='carlos.ramos@gmail.com'),      'Carlos',    'Ramos',    '+51 987 111 001','Av. Larco 210, Miraflores',          '1988-04-12','40011221','Platinum', 8200,15000, 1450.00,DATE_SUB(NOW(),INTERVAL 340 DAY)),
((SELECT id FROM usuarios WHERE correo='lucia.fernandez@gmail.com'),   'Lucía',     'Fernández','+51 987 111 002','Jr. Ucayali 340, Lima',               '1995-09-23','41022332','Gold',     5400, 8000,  620.50,DATE_SUB(NOW(),INTERVAL 310 DAY)),
((SELECT id FROM usuarios WHERE correo='miguel.torres@hotmail.com'),   'Miguel',    'Torres',   '+51 987 111 003','Calle Los Pinos 88, Surco',           '1990-01-30','42033443','Bronze',    900, 1000,   85.00,DATE_SUB(NOW(),INTERVAL 280 DAY)),
((SELECT id FROM usuarios WHERE correo='valentina.rojas@gmail.com'),   'Valentina', 'Rojas',    '+51 987 111 004','Av. Arequipa 1500, Lince',            '1999-06-18','43044554','Elite',   15300,20000, 3200.00,DATE_SUB(NOW(),INTERVAL 250 DAY)),
((SELECT id FROM usuarios WHERE correo='jose.medina@outlook.com'),     'José',      'Medina',   '+51 987 111 005','Jr. Cusco 220, Cercado',              '1985-11-05','44055665','Silver',   2100, 3000,    0.00,DATE_SUB(NOW(),INTERVAL 220 DAY)),
((SELECT id FROM usuarios WHERE correo='ana.castillo@gmail.com'),      'Ana',       'Castillo', '+51 987 111 006','Av. Brasil 900, Jesús María',         '1993-03-14','45066776','Gold',     6100, 8000,  980.20,DATE_SUB(NOW(),INTERVAL 200 DAY)),
((SELECT id FROM usuarios WHERE correo='diego.vargas@gmail.com'),      'Diego',     'Vargas',   '+51 987 111 007','Calle Las Begonias 400, San Isidro',  '1991-08-09','46077887','Bronze',    450, 1000,  120.00,DATE_SUB(NOW(),INTERVAL 180 DAY)),
((SELECT id FROM usuarios WHERE correo='camila.suarez@hotmail.com'),   'Camila',    'Suárez',   '+51 987 111 008','Av. Salaverry 700, Magdalena',        '1997-12-01','47088998','Silver',   1800, 3000,  310.75,DATE_SUB(NOW(),INTERVAL 150 DAY)),
((SELECT id FROM usuarios WHERE correo='fernando.paredes@gmail.com'),  'Fernando',  'Paredes',  '+51 987 111 009','Jr. Amazonas 155, Breña',             '1986-02-27','48099009','Bronze',    300, 1000,   60.00,DATE_SUB(NOW(),INTERVAL 120 DAY)),
((SELECT id FROM usuarios WHERE correo='daniela.morales@gmail.com'),   'Daniela',   'Morales',  '+51 987 111 010','Av. Angamos 500, Surquillo',          '1994-07-16','49100110','Gold',     5700, 8000,  750.40,DATE_SUB(NOW(),INTERVAL  95 DAY)),
((SELECT id FROM usuarios WHERE correo='ricardo.espinoza@outlook.com'),'Ricardo',   'Espinoza', '+51 987 111 011','Calle Berlín 330, Miraflores',        '1989-10-22','50111221','Bronze',    200, 1000, 1000.00,DATE_SUB(NOW(),INTERVAL  70 DAY)),
((SELECT id FROM usuarios WHERE correo='paola.guerrero@gmail.com'),    'Paola',     'Guerrero', '+51 987 111 012','Av. Javier Prado 1200, San Borja',    '1996-05-08','51122332','Silver',   2300, 3000,  480.00,DATE_SUB(NOW(),INTERVAL  50 DAY)),
((SELECT id FROM usuarios WHERE correo='alan.chavez@gmail.com'),       'Alan',      'Chávez',   '+51 987 111 013','Jr. Puno 88, Cercado',                '2002-01-19','52133443','Bronze',     80, 1000, 1000.00,DATE_SUB(NOW(),INTERVAL  30 DAY)),
((SELECT id FROM usuarios WHERE correo='sofia.delgado@hotmail.com'),   'Sofía',     'Delgado',  '+51 987 111 014','Av. La Marina 2100, San Miguel',      '1998-09-03','53144554','Bronze',     30, 1000, 1000.00,DATE_SUB(NOW(),INTERVAL  15 DAY)),
((SELECT id FROM usuarios WHERE correo='bruno.salinas@gmail.com'),     'Bruno',     'Salinas',  '+51 987 111 015','Av. Petit Thouars 3000, Lince',       '2000-04-25','54155665','Bronze',     10, 1000, 1000.00,DATE_SUB(NOW(),INTERVAL   5 DAY)),
((SELECT id FROM usuarios WHERE correo='jorge.salazar@gmail.com'),     'Jorge',     'Salazar',  '+51 987 200 001','Av. Pardo 500, Miraflores',           '1987-03-11','60111221','Bronze',    850, 1000,  320.00,DATE_SUB(NOW(),INTERVAL 400 DAY)),
((SELECT id FROM usuarios WHERE correo='valeria.rios@gmail.com'),      'Valeria',   'Ríos',     '+51 987 200 002','Jr. Tacna 210, Cercado',              '1994-07-22','61122332','Elite',   14200,20000, 1580.50,DATE_SUB(NOW(),INTERVAL 260 DAY)),
((SELECT id FROM usuarios WHERE correo='cesar.medina@hotmail.com'),    'César',     'Medina',   '+51 987 200 003','Av. Brasil 300, Pueblo Libre',        '1990-12-05','62133443','Gold',     6600, 8000,  890.00,DATE_SUB(NOW(),INTERVAL 190 DAY)),
((SELECT id FROM usuarios WHERE correo='paola.chavez@gmail.com'),      'Paola',     'Chávez',   '+51 987 200 004','Calle Schell 150, Miraflores',        '1996-02-14','63144554','Platinum', 9800,10000, 2100.75,DATE_SUB(NOW(),INTERVAL 140 DAY)),
((SELECT id FROM usuarios WHERE correo='bruno.aguilar@yahoo.com'),     'Bruno',     'Aguilar',  '+51 987 200 005','Av. Universitaria 800, San Miguel',   '1992-09-30','64155665','Silver',   1500, 3000,   50.00,DATE_SUB(NOW(),INTERVAL 100 DAY)),
((SELECT id FROM usuarios WHERE correo='daniela.reyes@outlook.com'),   'Daniela',   'Reyes',    '+51 987 200 006','Jr. Junín 400, Cercado',              '2000-05-18','65166776','Bronze',    400, 1000,  150.00,DATE_SUB(NOW(),INTERVAL  60 DAY)),
((SELECT id FROM usuarios WHERE correo='felipe.navarro@gmail.com'),    'Felipe',    'Navarro',  '+51 987 200 007','Av. Benavides 1900, Surco',           '1985-11-27','66177887','Elite',   16200,20000, 3400.00,DATE_SUB(NOW(),INTERVAL  20 DAY)),
((SELECT id FROM usuarios WHERE correo='ines.rodriguez@hotmail.com'),  'Inés',      'Rodríguez','+51 987 200 008','Calle Los Álamos 90, La Molina',      '1993-01-09','67188998','Silver',   1100, 3000,    0.00,DATE_SUB(NOW(),INTERVAL 500 DAY)),
-- 20 nuevos
((SELECT id FROM usuarios WHERE correo='laura.mendez@gmail.com'),      'Laura',     'Méndez',   '+51 987 300 001','Av. Tacna 101, Lima',                 '2001-03-15','71100001','Bronze',     50, 1000,  500.00,DATE_SUB(NOW(),INTERVAL  10 DAY)),
((SELECT id FROM usuarios WHERE correo='kevin.quispe@hotmail.com'),    'Kevin',     'Quispe',   '+51 987 300 002','Jr. Loreto 45, Callao',               '1999-07-22','71100002','Bronze',    120, 1000,  250.00,DATE_SUB(NOW(),INTERVAL  22 DAY)),
((SELECT id FROM usuarios WHERE correo='rosa.huanca@gmail.com'),       'Rosa',      'Huanca',   '+51 987 300 003','Calle Real 78, Huancayo',             '1985-11-30','71100003','Bronze',     20, 1000,    0.00,DATE_SUB(NOW(),INTERVAL 600 DAY)),
((SELECT id FROM usuarios WHERE correo='carlos.ticona@outlook.com'),   'Carlos',    'Ticona',   '+51 987 300 004','Av. Grau 200, Arequipa',              '1993-05-18','71100004','Bronze',    310, 1000,  180.00,DATE_SUB(NOW(),INTERVAL  45 DAY)),
((SELECT id FROM usuarios WHERE correo='andrea.loza@gmail.com'),       'Andrea',    'Loza',     '+51 987 300 005','Jr. Camaná 330, Lima',                '1996-09-04','71100005','Silver',   1200, 3000,  420.50,DATE_SUB(NOW(),INTERVAL  80 DAY)),
((SELECT id FROM usuarios WHERE correo='paul.mamani@gmail.com'),       'Paul',      'Mamani',   '+51 987 300 006','Av. Saenz Peña 15, Lima',             '1990-02-14','71100006','Silver',   2500, 3000,  780.00,DATE_SUB(NOW(),INTERVAL 130 DAY)),
((SELECT id FROM usuarios WHERE correo='luciana.vidal@hotmail.com'),   'Luciana',   'Vidal',    '+51 987 300 007','Calle Colón 88, Trujillo',            '1994-06-27','71100007','Silver',   1700, 3000,    0.00,DATE_SUB(NOW(),INTERVAL 200 DAY)),
((SELECT id FROM usuarios WHERE correo='sergio.paz@gmail.com'),        'Sergio',    'Paz',      '+51 987 300 008','Av. Bolognesi 560, Miraflores',       '1988-12-09','71100008','Gold',     4200, 7000, 1340.00,DATE_SUB(NOW(),INTERVAL 160 DAY)),
((SELECT id FROM usuarios WHERE correo='natalia.condori@gmail.com'),   'Natalia',   'Condori',  '+51 987 300 009','Jr. Ica 77, Surco',                   '1997-04-23','71100009','Gold',     3800, 7000,  960.75,DATE_SUB(NOW(),INTERVAL 220 DAY)),
((SELECT id FROM usuarios WHERE correo='marco.flores@outlook.com'),    'Marco',     'Flores',   '+51 987 300 010','Av. Arequipa 2200, Miraflores',       '1986-08-16','71100010','Gold',     5100, 7000, 1105.30,DATE_SUB(NOW(),INTERVAL 310 DAY)),
((SELECT id FROM usuarios WHERE correo='gabriela.nina@gmail.com'),     'Gabriela',  'Nina',     '+51 987 300 011','Calle Las Orquídeas 12, Surco',       '1991-01-05','71100011','Gold',     6800, 7000, 2300.00,DATE_SUB(NOW(),INTERVAL 270 DAY)),
((SELECT id FROM usuarios WHERE correo='rodrigo.apaza@gmail.com'),     'Rodrigo',   'Apaza',    '+51 987 300 012','Av. La Encalada 800, Surco',          '1983-10-31','71100012','Platinum', 8500,15000, 3100.00,DATE_SUB(NOW(),INTERVAL 380 DAY)),
((SELECT id FROM usuarios WHERE correo='isabel.chura@hotmail.com'),    'Isabel',    'Chura',    '+51 987 300 013','Jr. Moquegua 440, Lima',              '1995-03-20','71100013','Platinum', 9200,15000, 2650.80,DATE_SUB(NOW(),INTERVAL 290 DAY)),
((SELECT id FROM usuarios WHERE correo='javier.callata@gmail.com'),    'Javier',    'Callata',  '+51 987 300 014','Av. Universitaria 1100, San Miguel',   '1980-07-12','71100014','Platinum',11000,15000, 4800.00,DATE_SUB(NOW(),INTERVAL 420 DAY)),
((SELECT id FROM usuarios WHERE correo='victoria.yana@gmail.com'),     'Victoria',  'Yana',     '+51 987 300 015','Calle Berlín 90, Miraflores',         '1989-05-25','71100015','Elite',   15800,20000, 5200.00,DATE_SUB(NOW(),INTERVAL 480 DAY)),
((SELECT id FROM usuarios WHERE correo='alejandro.cusi@outlook.com'),  'Alejandro', 'Cusi',     '+51 987 300 016','Av. Javier Prado 3400, San Borja',    '1982-11-08','71100016','Elite',   18500,20000, 7400.50,DATE_SUB(NOW(),INTERVAL 530 DAY)),
((SELECT id FROM usuarios WHERE correo='diana.huanca@gmail.com'),      'Diana',     'Huanca',   '+51 987 300 017','Av. Tupac Amaru 550, Comas',          '2000-08-19','71100017','Bronze',    780, 1000,  340.00,DATE_SUB(NOW(),INTERVAL  35 DAY)),
((SELECT id FROM usuarios WHERE correo='felix.ari@gmail.com'),         'Félix',     'Ari',      '+51 987 300 018','Jr. Carabaya 120, Lima',              '1993-12-02','71100018','Silver',   1950, 3000,  620.00,DATE_SUB(NOW(),INTERVAL 110 DAY)),
((SELECT id FROM usuarios WHERE correo='milagros.coila@hotmail.com'),  'Milagros',  'Coila',    '+51 987 300 019','Av. Brasil 1400, Pueblo Libre',        '1990-06-14','71100019','Gold',     5500, 7000, 1450.25,DATE_SUB(NOW(),INTERVAL 240 DAY)),
((SELECT id FROM usuarios WHERE correo='thiago.turpo@gmail.com'),      'Thiago',    'Turpo',    '+51 987 300 020','Calle Los Ficus 33, La Molina',        '1987-09-28','71100020','Platinum',12500,15000, 6100.00,DATE_SUB(NOW(),INTERVAL 190 DAY));

-- ============================================================
-- CONFIGURACIONES, JUEGOS, PROMOCIONES
-- ============================================================

INSERT INTO configuraciones (clave, valor, descripcion) VALUES
('saldo_inicial_demo',         '1000.00','Saldo inicial para clientes nuevos en modo demo'),
('xp_por_apuesta',             '10',     'XP ganado por cada apuesta realizada'),
('xp_por_premio',              '50',     'XP ganado por cada premio obtenido'),
('minimo_retiro',              '50.00',  'Monto mínimo para solicitar retiro'),
('maximo_retiro_diario',       '5000.00','Límite diario de retiro por cliente'),
('porcentaje_cashback_bronze', '0.05',   'Cashback semanal tier Bronze'),
('porcentaje_cashback_silver', '0.08',   'Cashback semanal tier Silver'),
('porcentaje_cashback_gold',   '0.10',   'Cashback semanal tier Gold'),
('porcentaje_cashback_platinum','0.12',  'Cashback semanal tier Platinum'),
('porcentaje_cashback_elite',  '0.15',   'Cashback semanal tier Elite');

INSERT INTO juegos (nombre,categoria,descripcion,min_apuesta,max_apuesta,win_rate,volatilidad,imagen_url) VALUES
('Boardwalk Nights: Slots','slots',    'Tragamonedas temático con jackpot progresivo',          1.00,  500.00,96.50,'media','/images/juegos/tragamonedas.jpeg'),
('Blackjack Elite',        'blackjack','Blackjack clásico con dealer en vivo, RTP 99.5%',       5.00, 2000.00,99.50,'baja', '/images/juegos/Blackjack.jpeg'),
('Neon Roulette',          'ruleta',   'Ruleta europea con multiplicadores neon',               1.00, 1000.00,97.30,'media','/images/juegos/rulete.jpeg'),
('Baccarat Prestige',      'baccarat', 'Baccarat VIP con side bets en tiempo real',            10.00, 5000.00,98.94,'baja', '/images/juegos/baccarat-prestigio.png'),
('Cyber Poker',            'poker',    'Texas Holdem contra la casa con progresivo',            5.00, 2500.00,97.80,'alta', '/images/juegos/poker.jpeg'),
('Craps Pro',              'craps',    'Dados con todas las apuestas de casino tradicional',    2.00, 1000.00,98.64,'media','/images/juegos/dados.jpeg'),
('Diamond Slots',          'slots',    'Slots alta volatilidad, tiradas gratis x10',            0.50,  250.00,94.20,'alta', '/images/juegos/tragamoneda-vip.png'),
('Atlantic VIP Roulette',  'ruleta',   'Ruleta americana premium con racetrack',                5.00, 5000.00,94.74,'alta', '/images/juegos/ruleta-vip.png');

-- NOTA: se agregó 'Apuesta Gratis Bronze' (tier Bronze) para que los clientes
-- Bronze tengan una promo apostable además de 'Torneo Midnight', ya que
-- 'Bienvenida Bronze' es de tipo deposito_duplicado y solo aplica al recargar.
INSERT INTO promociones (nombre,descripcion,tipo,valor,min_apuesta,max_beneficio,fecha_inicio,fecha_fin,usos_maximos,tier_objetivo,estado) VALUES
('Bienvenida Bronze',        'Duplica tu primer depósito hasta S/ 200',              'deposito_duplicado',1.0000, 20.00,   200.00,DATE_SUB(NOW(),INTERVAL 1 DAY),DATE_ADD(NOW(),INTERVAL  30 DAY),  1,'Bronze',  'activa'),
('Bono de Fin de Semana',    '20% extra en depósitos del sábado',                    'bono_porcentaje',   0.2000, 50.00,   500.00,DATE_SUB(NOW(),INTERVAL 1 DAY),DATE_ADD(NOW(),INTERVAL  60 DAY),  2,'Silver',  'activa'),
('Torneo Midnight',          'Pozo S/ 60,000 en slots. Top 10 ganan premios',        'torneo',            0.0000,  5.00, 60000.00,DATE_SUB(NOW(),INTERVAL 1 DAY),DATE_ADD(NOW(),INTERVAL   7 DAY),999,'Bronze',  'activa'),
('Apuesta Gratis Bronze',    'Apuesta gratis de hasta S/ 10 en cualquier juego',     'apuesta_gratis',   10.0000,  0.00,    10.00,DATE_SUB(NOW(),INTERVAL 1 DAY),DATE_ADD(NOW(),INTERVAL  30 DAY),  1,'Bronze',  'activa'),
('Apuesta Gratis Gold',      'Apuesta gratis de hasta S/ 25 en cualquier juego',     'apuesta_gratis',   25.0000,  0.00,    25.00,DATE_SUB(NOW(),INTERVAL 1 DAY),DATE_ADD(NOW(),INTERVAL  14 DAY),  1,'Gold',    'activa'),
('Cashback Semanal Platinum','12% cashback sobre pérdidas netas de la semana',       'cashback',          0.1200,  0.00,  2000.00,DATE_SUB(NOW(),INTERVAL 1 DAY),DATE_ADD(NOW(),INTERVAL 365 DAY),  1,'Platinum','activa');

-- ============================================================
-- USUARIOS ADMIN/EMPLEADOS
-- ============================================================

INSERT INTO usuarios (correo,contrasena_hash,tipo_usuario,estado) VALUES
('admin@atlanticcity.com',     '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','admin',   'activo'),
('caja1@atlanticcity.com',     '$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','empleado','activo'),
('supervisor@atlanticcity.com','$2a$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi','empleado','activo');

INSERT INTO empleados (id_usuario,nombre,apellido,cargo,departamento,telefono,fecha_contratacion,activo,permisos) VALUES
((SELECT id FROM usuarios WHERE correo='admin@atlanticcity.com'),    'Administrador','Sistema','Director General',   'Administración','+51 999 000 001','2024-01-15',TRUE,'{"all":true}'),
((SELECT id FROM usuarios WHERE correo='caja1@atlanticcity.com'),    'Rosa',         'Ibáñez', 'Cajera',             'Pagos',         '+51 999 100 010','2024-05-10',TRUE,'{"pagos":true}'),
((SELECT id FROM usuarios WHERE correo='supervisor@atlanticcity.com'),'Hugo',        'Vega',   'Supervisor de Sala', 'Operaciones',   '+51 999 100 011','2024-02-20',TRUE,'{"reclamos":true,"clientes":true,"promociones":true}');

-- ============================================================
-- 7. VISITAS
-- ============================================================

INSERT INTO visitas (id_usuario,tipo_usuario,ip_address,user_agent,dispositivo,navegador,sistema_operativo,fecha_entrada,fecha_salida,duracion_segundos,pagina_ultima)
SELECT u.id,'cliente',
  CONCAT('190.42.',FLOOR(1+RAND()*250),'.',FLOOR(1+RAND()*250)),
  'Mozilla/5.0',ELT(FLOOR(1+RAND()*3),'web','mobile','tablet'),
  ELT(FLOOR(1+RAND()*3),'Chrome','Safari','Firefox'),
  ELT(FLOOR(1+RAND()*3),'Windows','Android','iOS'),
  DATE_SUB(NOW(),INTERVAL FLOOR(RAND()*60) DAY)-INTERVAL FLOOR(RAND()*23) HOUR,
  DATE_SUB(NOW(),INTERVAL FLOOR(RAND()*60) DAY),
  FLOOR(60+RAND()*3000),'/panelJuegos'
FROM usuarios u,(SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4) n
WHERE u.tipo_usuario='cliente';

INSERT INTO visitas (id_usuario,tipo_usuario,ip_address,user_agent,dispositivo,navegador,sistema_operativo,fecha_entrada,fecha_salida,duracion_segundos,pagina_ultima) VALUES
((SELECT id FROM usuarios WHERE correo='sergio.paz@gmail.com'),       'cliente','190.20.1.8', 'Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 1 DAY), NOW(),                                              5400,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='sergio.paz@gmail.com'),       'cliente','190.20.1.8', 'Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 3 DAY), DATE_SUB(NOW(),INTERVAL 3 DAY)+INTERVAL 90 MINUTE, 5400,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='sergio.paz@gmail.com'),       'cliente','190.20.1.8', 'Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 7 DAY), DATE_SUB(NOW(),INTERVAL 7 DAY)+INTERVAL 80 MINUTE, 4800,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='victoria.yana@gmail.com'),    'cliente','190.20.1.15','Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 1 DAY), NOW(),                                              9000,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='victoria.yana@gmail.com'),    'cliente','190.20.1.15','Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 3 DAY), DATE_SUB(NOW(),INTERVAL 3 DAY)+INTERVAL 130 MINUTE,7800,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='alejandro.cusi@outlook.com'), 'cliente','190.20.1.16','Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 1 DAY), NOW(),                                             10200,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='alejandro.cusi@outlook.com'), 'cliente','190.20.1.16','Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 2 DAY), DATE_SUB(NOW(),INTERVAL 2 DAY)+INTERVAL 150 MINUTE,9000,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='rodrigo.apaza@gmail.com'),    'cliente','190.20.1.12','Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 1 DAY), NOW(),                                              7200,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='rodrigo.apaza@gmail.com'),    'cliente','190.20.1.12','Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 4 DAY), DATE_SUB(NOW(),INTERVAL 4 DAY)+INTERVAL 110 MINUTE,6600,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='javier.callata@gmail.com'),   'cliente','190.20.1.14','Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 2 DAY), DATE_SUB(NOW(),INTERVAL 2 DAY)+INTERVAL 120 MINUTE,7200,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='thiago.turpo@gmail.com'),     'cliente','190.20.1.20','Mozilla/5.0','web',   'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 1 DAY), NOW(),                                              6600,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='felipe.navarro@gmail.com'),   'cliente','201.55.90.60','Mozilla/5.0','web',  'Chrome', 'Windows',DATE_SUB(NOW(),INTERVAL 1 DAY), NOW(),                                              9000,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='valeria.rios@gmail.com'),     'cliente','181.65.32.20','Mozilla/5.0','web',  'Firefox','Windows', DATE_SUB(NOW(),INTERVAL 2 DAY), DATE_SUB(NOW(),INTERVAL 2 DAY)+INTERVAL 60 MINUTE, 3600,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='paola.chavez@gmail.com'),     'cliente','177.90.23.44','Mozilla/5.0','web',  'Chrome', 'Windows', DATE_SUB(NOW(),INTERVAL 3 DAY), DATE_SUB(NOW(),INTERVAL 3 DAY)+INTERVAL 120 MINUTE,7200,'/panelJuegos'),
((SELECT id FROM usuarios WHERE correo='milagros.coila@hotmail.com'), 'cliente','190.20.1.19','Mozilla/5.0','web',   'Firefox','Windows', DATE_SUB(NOW(),INTERVAL 2 DAY), DATE_SUB(NOW(),INTERVAL 2 DAY)+INTERVAL 75 MINUTE, 4500,'/panelJuegos');

-- ============================================================
-- 8. APUESTAS (via stored procedure)
-- ============================================================

-- Apuestas batch 1 (clientes originales)
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='40011221'),1,  50.00,NULL,'ganada', 2.5, 125.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='40011221'),3,  30.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='41022332'),2, 100.00,NULL,'ganada', 3.0, 300.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='42033443'),1,   5.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='43044554'),4, 200.00,NULL,'ganada', 1.8, 360.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='43044554'),7,  40.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='45066776'),5,  60.00,NULL,'ganada', 2.2, 132.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='46077887'),1,  10.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='47088998'),6,  25.00,NULL,'ganada', 4.0, 100.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='49100110'),8, 150.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='50111221'),2, 500.00,NULL,'ganada', 1.5, 750.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='51122332'),3,  45.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='52133443'),1,  20.00,NULL,'ganada', 2.0,  40.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='53144554'),7,  15.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='54155665'),1,  25.00,NULL,'ganada', 1.5,  37.50);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='60111221'),1, 150.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='60111221'),3, 100.00,NULL,'ganada', 1.6, 160.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='61122332'),4, 800.00,NULL,'ganada', 1.2, 960.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='62133443'),2, 400.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='62133443'),1, 300.00,NULL,'ganada', 1.5, 450.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='63144554'),4,1500.00,NULL,'ganada', 1.1,1650.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='64155665'),1,  40.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='65166776'),3, 100.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='66177887'),8,2000.00,NULL,'ganada', 1.05,2100.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='67188998'),1, 200.00,NULL,'perdida',1.0,   0.00);

-- Apuestas batch 2 (20 nuevos)
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100001'),1,  20.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100001'),7,  15.00,NULL,'ganada', 2.0,  30.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100002'),3,  10.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100002'),1,  25.00,NULL,'ganada', 1.8,  45.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100004'),2,  30.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100004'),3,  20.00,NULL,'ganada', 2.5,  50.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100005'),2, 100.00,NULL,'ganada', 1.5, 150.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100005'),5,  80.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100005'),1,  50.00,NULL,'ganada', 3.0, 150.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100006'),3, 150.00,NULL,'ganada', 1.4, 210.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100006'),6, 200.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100008'),4, 300.00,NULL,'ganada', 1.6, 480.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100008'),2, 400.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100008'),5, 250.00,NULL,'ganada', 2.2, 550.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100009'),3, 200.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100009'),1, 150.00,NULL,'ganada', 1.9, 285.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100010'),5, 500.00,NULL,'ganada', 1.3, 650.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100010'),4, 600.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100011'),4, 800.00,NULL,'ganada', 1.7,1360.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100011'),2, 500.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100011'),5, 600.00,NULL,'ganada', 2.0,1200.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100012'),4,1000.00,NULL,'ganada', 1.4,1400.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100012'),5, 800.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100012'),2,1200.00,NULL,'ganada', 1.2,1440.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100013'),4, 900.00,NULL,'ganada', 1.5,1350.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100013'),6, 700.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100014'),5,1500.00,NULL,'ganada', 1.3,1950.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100014'),4,2000.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100014'),2,1800.00,NULL,'ganada', 1.1,1980.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100015'),4,2000.00,NULL,'ganada', 1.8,3600.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100015'),5,1500.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100015'),8,3000.00,NULL,'ganada', 1.2,3600.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100016'),4,3000.00,NULL,'ganada', 1.5,4500.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100016'),5,2500.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100016'),8,4000.00,NULL,'ganada', 1.1,4400.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100017'),1,  50.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100017'),7,  80.00,NULL,'ganada', 2.8, 224.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100017'),3,  60.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100018'),2, 120.00,NULL,'ganada', 1.6, 192.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100018'),5, 150.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100019'),4, 400.00,NULL,'ganada', 1.7, 680.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100019'),5, 350.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100019'),2, 300.00,NULL,'ganada', 2.1, 630.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100020'),4,1200.00,NULL,'ganada', 1.4,1680.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100020'),5,1500.00,NULL,'perdida',1.0,   0.00);
CALL sp_procesar_apuesta((SELECT id FROM clientes WHERE dni='71100020'),8,2000.00,NULL,'ganada', 1.3,2600.00);

-- Recargas
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='42033443'), 100.00,'yape',         'YP-0001');
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='46077887'),  50.00,'transferencia','TR-0002');
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='48099009'), 200.00,'tarjeta',      'TJ-0003');
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='71100001'), 500.00,'yape',         'YP-N001');
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='71100002'), 250.00,'transferencia','TR-N002');
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='71100004'), 200.00,'yape',         'YP-N003');
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='71100008'),1000.00,'tarjeta',      'TJ-N004');
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='71100012'),2000.00,'transferencia','TR-N005');
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='71100015'),3000.00,'tarjeta',      'TJ-N006');
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='71100016'),5000.00,'cripto',       'CR-N007');
CALL sp_procesar_recarga((SELECT id FROM clientes WHERE dni='71100020'),4000.00,'transferencia','TR-N008');

-- Pagos pendientes / completados
INSERT INTO pagos (id_cliente,tipo,metodo,monto,estado) VALUES
((SELECT id FROM clientes WHERE dni='43044554'),'retiro','transferencia', 300.00,'pendiente'),
((SELECT id FROM clientes WHERE dni='41022332'),'retiro','yape',          150.00,'pendiente'),
((SELECT id FROM clientes WHERE dni='50111221'),'retiro','plin',          500.00,'completado'),
((SELECT id FROM clientes WHERE dni='71100012'),'retiro','transferencia',1500.00,'pendiente'),
((SELECT id FROM clientes WHERE dni='71100014'),'retiro','yape',          800.00,'pendiente'),
((SELECT id FROM clientes WHERE dni='71100015'),'retiro','transferencia',2000.00,'completado'),
((SELECT id FROM clientes WHERE dni='71100016'),'retiro','cripto',       3500.00,'completado'),
((SELECT id FROM clientes WHERE dni='71100020'),'retiro','transferencia',1000.00,'pendiente');

-- Reclamos
INSERT INTO reclamos (id_cliente,codigo,motivo,descripcion,estado,prioridad,id_empleado_asignado,respuesta_empleado,fecha_creacion,fecha_cierre) VALUES
((SELECT id FROM clientes WHERE dni='41022332'),'RC-1001','Problema con pago/retiro',           'Mi retiro lleva 3 días pendiente.',                               'pendiente','alta',  NULL,NULL,DATE_SUB(NOW(),INTERVAL  2 DAY),NULL),
((SELECT id FROM clientes WHERE dni='43044554'),'RC-1002','Promocion no aplicada',              'Apliqué el código de bienvenida y no se reflejó.',                'proceso',  'media', (SELECT id FROM empleados WHERE id_usuario=(SELECT id FROM usuarios WHERE correo='supervisor@atlanticcity.com')),NULL,DATE_SUB(NOW(),INTERVAL  5 DAY),NULL),
((SELECT id FROM clientes WHERE dni='46077887'),'RC-1003','Error en premio',                    'Gané en blackjack pero el saldo no se actualizó.',                'resuelto', 'critica',(SELECT id FROM empleados WHERE id_usuario=(SELECT id FROM usuarios WHERE correo='supervisor@atlanticcity.com')),'Se corrigió manualmente, disculpe.',DATE_SUB(NOW(),INTERVAL 10 DAY),DATE_SUB(NOW(),INTERVAL 9 DAY)),
((SELECT id FROM clientes WHERE dni='48099009'),'RC-1004','Apuesta no registrada correctamente','Hice una apuesta en ruleta y no aparece en mi historial.',        'escalado', 'alta',  NULL,NULL,DATE_SUB(NOW(),INTERVAL  1 DAY),NULL),
((SELECT id FROM clientes WHERE dni='71100005'),'RC-2001','Promocion no aplicada',              'Usé mi bono de bienvenida pero no se aplicó.',                    'pendiente','media', NULL,NULL,DATE_SUB(NOW(),INTERVAL  3 DAY),NULL),
((SELECT id FROM clientes WHERE dni='71100008'),'RC-2002','Error en premio',                    'Gané en Baccarat pero el premio no se reflejó en mi saldo.',      'proceso',  'alta',  (SELECT id FROM empleados WHERE id_usuario=(SELECT id FROM usuarios WHERE correo='supervisor@atlanticcity.com')),NULL,DATE_SUB(NOW(),INTERVAL  6 DAY),NULL),
((SELECT id FROM clientes WHERE dni='71100012'),'RC-2003','Problema con pago/retiro',           'Mi retiro de S/ 1,500 lleva 4 días en estado pendiente.',         'pendiente','alta',  NULL,NULL,DATE_SUB(NOW(),INTERVAL  4 DAY),NULL),
((SELECT id FROM clientes WHERE dni='71100015'),'RC-2004','Apuesta no registrada correctamente','Hice una apuesta en Slots y no aparece en mi historial.',         'resuelto', 'media', (SELECT id FROM empleados WHERE id_usuario=(SELECT id FROM usuarios WHERE correo='supervisor@atlanticcity.com')),NULL,DATE_SUB(NOW(),INTERVAL 10 DAY),DATE_SUB(NOW(),INTERVAL 9 DAY)),
((SELECT id FROM clientes WHERE dni='71100017'),'RC-2005','Otro',                               'No puedo acceder a la sección de promociones desde mi móvil.',    'pendiente','baja',  NULL,NULL,DATE_SUB(NOW(),INTERVAL  1 DAY),NULL);

-- Comunicaciones
INSERT INTO comunicaciones (id_cliente,tipo,canal,asunto,mensaje,estado,fecha_envio,fecha_lectura) VALUES
((SELECT id FROM clientes WHERE dni='40011221'),'bienvenida',  'email',  'Bienvenido a Atlantic City',  'Gracias por registrarte, disfruta tu bono.',                 'leida',  DATE_SUB(NOW(),INTERVAL 339 DAY),DATE_SUB(NOW(),INTERVAL 338 DAY)),
((SELECT id FROM clientes WHERE dni='44055665'),'reactivacion','sms',    'Te extrañamos',               'Vuelve y recibe un bono especial en tu próxima recarga.',    'enviada',DATE_SUB(NOW(),INTERVAL  30 DAY),NULL),
((SELECT id FROM clientes WHERE dni='43044554'),'promocion',   'push',   'Nueva promoción Gold',        'Tienes disponible una apuesta gratis de S/ 25.',            'leida',  DATE_SUB(NOW(),INTERVAL  15 DAY),DATE_SUB(NOW(),INTERVAL 14 DAY)),
((SELECT id FROM clientes WHERE dni='71100001'),'bienvenida',  'email',  'Bienvenido a Atlantic City',  'Tu cuenta está lista para jugar.',                          'leida',  DATE_SUB(NOW(),INTERVAL   9 DAY),DATE_SUB(NOW(),INTERVAL  8 DAY)),
((SELECT id FROM clientes WHERE dni='71100003'),'reactivacion','sms',    'Te echamos de menos',         'Han pasado 6 meses. Vuelve y recibe un bono especial.',      'enviada',DATE_SUB(NOW(),INTERVAL  30 DAY),NULL),
((SELECT id FROM clientes WHERE dni='71100007'),'reactivacion','sms',    'Tu cuenta está suspendida',   'Contacta soporte para reactivar tu cuenta.',                'enviada',DATE_SUB(NOW(),INTERVAL  15 DAY),NULL),
((SELECT id FROM clientes WHERE dni='71100015'),'notificacion','push',   'Premio acreditado',           'Tu premio de S/ 3,600 ha sido acreditado.',                 'leida',  DATE_SUB(NOW(),INTERVAL   5 DAY),DATE_SUB(NOW(),INTERVAL  4 DAY)),
((SELECT id FROM clientes WHERE dni='71100016'),'promocion',   'push',   'Torneo Elite disponible',     'Tienes acceso prioritario al torneo Midnight.',             'leida',  DATE_SUB(NOW(),INTERVAL   3 DAY),DATE_SUB(NOW(),INTERVAL  2 DAY)),
((SELECT id FROM clientes WHERE dni='71100019'),'notificacion','sistema','Cashback aplicado',           'Se aplicó cashback de S/ 42 en tus pérdidas.',              'leida',  DATE_SUB(NOW(),INTERVAL   2 DAY),DATE_SUB(NOW(),INTERVAL  1 DAY)),
((SELECT id FROM clientes WHERE dni='71100020'),'notificacion','push',   'Retiro procesado',            'Tu retiro de S/ 1,000 ha sido procesado.',                  'leida',  DATE_SUB(NOW(),INTERVAL   1 DAY),NOW());

-- ============================================================
-- 9. FUNCIONALIDADES NUEVAS
-- ============================================================

-- 9.1 Asignar promociones a todos los clientes según su tier
-- (esto ya cubre 'Apuesta Gratis Bronze' automáticamente, al hacer match por tier)
INSERT INTO cliente_promociones (id_cliente,id_promocion,usos_disponibles,usos_realizados,estado)
SELECT c.id, p.id, p.usos_maximos, 0, 'activa'
FROM clientes c JOIN promociones p ON p.tier_objetivo = c.tier AND p.estado = 'activa';

-- Marcar como usadas las de los clientes más activos
UPDATE cliente_promociones
SET usos_realizados=1, usos_disponibles=GREATEST(usos_disponibles-1,0),
    fecha_uso_ultimo=DATE_SUB(NOW(),INTERVAL 5 DAY),
    estado=CASE WHEN usos_disponibles<=1 THEN 'usada' ELSE 'activa' END
WHERE id_cliente IN (
  SELECT id FROM clientes WHERE dni IN ('71100008','71100012','71100015','71100016','71100019','71100020',
                                        '43044554','61122332','63144554','66177887')
);

-- 9.2 Standings del Torneo Midnight (id=3)
INSERT INTO torneo_participaciones (id_promocion,id_cliente,monto_total_apostado,apuestas_count,fecha_ultima_apuesta) VALUES
(3,(SELECT id FROM clientes WHERE dni='71100016'),12500.00,18,DATE_SUB(NOW(),INTERVAL  1 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100015'),10800.00,15,DATE_SUB(NOW(),INTERVAL  2 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100020'), 9200.00,14,DATE_SUB(NOW(),INTERVAL  1 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100014'), 7400.00,12,DATE_SUB(NOW(),INTERVAL  3 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100012'), 6800.00,11,DATE_SUB(NOW(),INTERVAL  2 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100013'), 5900.00,10,DATE_SUB(NOW(),INTERVAL  4 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100011'), 4300.00, 9,DATE_SUB(NOW(),INTERVAL  3 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100010'), 3100.00, 8,DATE_SUB(NOW(),INTERVAL  5 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100008'), 2700.00, 7,DATE_SUB(NOW(),INTERVAL  4 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100009'), 2400.00, 6,DATE_SUB(NOW(),INTERVAL  6 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100019'), 1850.00, 5,DATE_SUB(NOW(),INTERVAL  5 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100006'), 1600.00, 4,DATE_SUB(NOW(),INTERVAL  7 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100005'), 1200.00, 4,DATE_SUB(NOW(),INTERVAL  8 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100018'),  950.00, 3,DATE_SUB(NOW(),INTERVAL  6 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100017'),  620.00, 3,DATE_SUB(NOW(),INTERVAL  9 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100004'),  380.00, 2,DATE_SUB(NOW(),INTERVAL 10 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100002'),  240.00, 2,DATE_SUB(NOW(),INTERVAL 12 DAY)),
(3,(SELECT id FROM clientes WHERE dni='71100001'),  120.00, 1,DATE_SUB(NOW(),INTERVAL 14 DAY));

-- 9.3 Log de sugerencias
INSERT INTO promocion_sugerencias_log (id_cliente,id_promocion,puntaje,motivo,fecha_sugerida) VALUES
((SELECT id FROM clientes WHERE dni='71100016'),3,50,'Eres un jugador activo, participa en el torneo',DATE_SUB(NOW(),INTERVAL 15 DAY)),
((SELECT id FROM clientes WHERE dni='71100015'),3,50,'Eres un jugador activo, participa en el torneo',DATE_SUB(NOW(),INTERVAL 14 DAY)),
((SELECT id FROM clientes WHERE dni='71100020'),3,50,'Eres un jugador activo, participa en el torneo',DATE_SUB(NOW(),INTERVAL 13 DAY)),
((SELECT id FROM clientes WHERE dni='71100012'),3,45,'Eres un jugador activo, participa en el torneo',DATE_SUB(NOW(),INTERVAL 12 DAY)),
((SELECT id FROM clientes WHERE dni='71100008'),3,45,'Eres un jugador activo, participa en el torneo',DATE_SUB(NOW(),INTERVAL 10 DAY)),
((SELECT id FROM clientes WHERE dni='71100019'),3,40,'Eres un jugador activo, participa en el torneo',DATE_SUB(NOW(),INTERVAL  9 DAY)),
((SELECT id FROM clientes WHERE dni='71100013'),5,55,'Recupera parte de tus apuestas recientes',      DATE_SUB(NOW(),INTERVAL  8 DAY)),
((SELECT id FROM clientes WHERE dni='71100014'),5,55,'Recupera parte de tus apuestas recientes',      DATE_SUB(NOW(),INTERVAL  7 DAY)),
((SELECT id FROM clientes WHERE dni='71100009'),5,50,'Recupera parte de tus apuestas recientes',      DATE_SUB(NOW(),INTERVAL  6 DAY)),
((SELECT id FROM clientes WHERE dni='71100003'),1,60,'Te extrañamos, vuelve con este beneficio',      DATE_SUB(NOW(),INTERVAL 30 DAY)),
((SELECT id FROM clientes WHERE dni='71100007'),1,58,'Te extrañamos, vuelve con este beneficio',      DATE_SUB(NOW(),INTERVAL 20 DAY)),
((SELECT id FROM clientes WHERE dni='71100018'),1,55,'Te extrañamos, vuelve con este beneficio',      DATE_SUB(NOW(),INTERVAL 10 DAY)),
((SELECT id FROM clientes WHERE dni='71100005'),2,35,'Disponible para tu nivel',                      DATE_SUB(NOW(),INTERVAL  5 DAY)),
((SELECT id FROM clientes WHERE dni='71100006'),2,35,'Disponible para tu nivel',                      DATE_SUB(NOW(),INTERVAL  4 DAY)),
((SELECT id FROM clientes WHERE dni='71100018'),2,30,'Disponible para tu nivel',                      DATE_SUB(NOW(),INTERVAL  3 DAY)),
((SELECT id FROM clientes WHERE dni='71100016'),3,50,'Eres un jugador activo, participa en el torneo',DATE_SUB(NOW(),INTERVAL  5 DAY)),
((SELECT id FROM clientes WHERE dni='71100015'),3,50,'Eres un jugador activo, participa en el torneo',DATE_SUB(NOW(),INTERVAL  4 DAY)),
((SELECT id FROM clientes WHERE dni='71100013'),5,55,'Recupera parte de tus apuestas recientes',      DATE_SUB(NOW(),INTERVAL  2 DAY));

-- 9.4 Segmentación inicial (snapshot de todos los clientes)
INSERT INTO cliente_segmentacion (id_cliente,total_visitas,gasto_acumulado,segmento_frecuencia,segmento_gasto,ajustado_manual,ajustado_por,motivo_ajuste,fecha_calculo)
SELECT c.id,
  COUNT(DISTINCT v.id),
  COALESCE(SUM(a.monto),0),
  CASE WHEN COUNT(DISTINCT v.id)>=20 THEN 'Frecuente' WHEN COUNT(DISTINCT v.id)>=5 THEN 'Regular' ELSE 'Ocasional' END,
  CASE WHEN COALESCE(SUM(a.monto),0)>=5000 THEN 'Alto gasto' WHEN COALESCE(SUM(a.monto),0)>=1000 THEN 'Gasto medio' ELSE 'Bajo gasto' END,
  FALSE,NULL,NULL,NOW()
FROM clientes c
JOIN usuarios u ON c.id_usuario=u.id
LEFT JOIN visitas  v ON v.id_usuario=u.id
LEFT JOIN apuestas a ON a.id_cliente=c.id
GROUP BY c.id;

-- 9.5 Cobertura de valores ENUM restantes en premios.tipo_premio y movimientos.tipo
-- (los INSERT anteriores y los procedimientos sp_procesar_* ya generan ejemplos de
--  tipo_premio='dinero' y de movimientos tipo apuesta/premio/recarga/retiro; aquí se
--  añaden ejemplos de los tipos que faltaban, cada uno amarrado a un cliente y, cuando
--  aplica, a la apuesta/reclamo/promoción real que lo justifica)

-- premios.tipo_premio='bono' -> Miguel Torres perdió su única apuesta (juego 1, S/5.00)
-- y recibe un bono de consuelo. Se acompaña del movimiento tipo='bono' correspondiente.
INSERT INTO premios (id_apuesta,id_cliente,monto_premio,tipo_premio,multiplicador,descripcion,bono_extra)
SELECT a.id,a.id_cliente,5.00,'bono',1.00,'Bono de consuelo por apuesta perdida',5.00
FROM apuestas a WHERE a.id_cliente=(SELECT id FROM clientes WHERE dni='42033443') AND a.resultado='perdida'
ORDER BY a.id DESC LIMIT 1;

INSERT INTO movimientos (id_cliente,tipo,detalle,monto,saldo_anterior,saldo_resultante)
SELECT id,'bono','Bono de consuelo acreditado',5.00,saldo,saldo+5.00
FROM clientes WHERE dni='42033443';
UPDATE clientes SET saldo=saldo+5.00 WHERE dni='42033443';

-- premios.tipo_premio='puntos' -> Sofía Delgado perdió su apuesta en Diamond Slots
-- y en su lugar recibe puntos de fidelidad (se reflejan también en xp_total).
INSERT INTO premios (id_apuesta,id_cliente,monto_premio,tipo_premio,multiplicador,descripcion)
SELECT a.id,a.id_cliente,0.00,'puntos',1.00,'100 puntos de fidelidad por participación'
FROM apuestas a WHERE a.id_cliente=(SELECT id FROM clientes WHERE dni='53144554') AND a.resultado='perdida'
ORDER BY a.id DESC LIMIT 1;
UPDATE clientes SET xp_total=xp_total+100 WHERE dni='53144554';

-- premios.tipo_premio='tiradas_gratis' -> Daniela Morales perdió su apuesta en Atlantic
-- VIP Roulette y recibe tiradas gratis en Diamond Slots como compensación.
INSERT INTO premios (id_apuesta,id_cliente,monto_premio,tipo_premio,multiplicador,descripcion)
SELECT a.id,a.id_cliente,0.00,'tiradas_gratis',1.00,'10 tiradas gratis en Diamond Slots'
FROM apuestas a WHERE a.id_cliente=(SELECT id FROM clientes WHERE dni='49100110') AND a.resultado='perdida'
ORDER BY a.id DESC LIMIT 1;

-- premios.tipo_premio='fisico' -> Daniela Reyes perdió su apuesta en Neon Roulette y
-- gana un premio físico por sorteo asociado a la promoción activa.
INSERT INTO premios (id_apuesta,id_cliente,monto_premio,tipo_premio,multiplicador,descripcion)
SELECT a.id,a.id_cliente,0.00,'fisico',1.00,'Premio físico: cena para dos en restaurante del casino'
FROM apuestas a WHERE a.id_cliente=(SELECT id FROM clientes WHERE dni='65166776') AND a.resultado='perdida'
ORDER BY a.id DESC LIMIT 1;

-- movimientos.tipo='ajuste' -> corrección manual del reclamo RC-1003 (Diego Vargas:
-- "Gané en blackjack pero el saldo no se actualizó" -> resuelto).
INSERT INTO movimientos (id_cliente,tipo,detalle,monto,saldo_anterior,saldo_resultante)
SELECT id,'ajuste','Ajuste manual por premio no acreditado en Blackjack (RC-1003)',45.00,saldo,saldo+45.00
FROM clientes WHERE dni='46077887';
UPDATE clientes SET saldo=saldo+45.00 WHERE dni='46077887';

-- movimientos.tipo='reversion' -> corrección del reclamo RC-2004 (Victoria Yana:
-- apuesta en Slots duplicada por error de sistema -> resuelto, se revierte el cargo extra).
INSERT INTO movimientos (id_cliente,tipo,detalle,monto,saldo_anterior,saldo_resultante)
SELECT id,'reversion','Reversión de cargo duplicado en apuesta de Slots (RC-2004)',20.00,saldo,saldo+20.00
FROM clientes WHERE dni='71100015';
UPDATE clientes SET saldo=saldo+20.00 WHERE dni='71100015';

-- movimientos.tipo='cashback' -> aplicación de la promoción "Cashback Semanal Platinum"
-- (12%) sobre la pérdida de S/2,000 de Javier Callata (tier Platinum) en Baccarat.
INSERT INTO movimientos (id_cliente,tipo,detalle,monto,saldo_anterior,saldo_resultante,id_referencia)
SELECT c.id,'cashback','Cashback semanal 12% sobre pérdidas (Platinum)',240.00,c.saldo,c.saldo+240.00,
       (SELECT id FROM promociones WHERE nombre='Cashback Semanal Platinum')
FROM clientes c WHERE c.dni='71100014';
UPDATE clientes SET saldo=saldo+240.00 WHERE dni='71100014';

-- movimientos.tipo='premio_torneo' -> premio provisional al líder del Torneo Midnight
-- (Alejandro Cusi, primer lugar en torneo_participaciones con S/12,500 apostados).
INSERT INTO movimientos (id_cliente,tipo,detalle,monto,saldo_anterior,saldo_resultante,id_referencia)
SELECT c.id,'premio_torneo','Premio de Torneo Midnight - 1er lugar provisional',1000.00,c.saldo,c.saldo+1000.00,
       (SELECT id FROM promociones WHERE nombre='Torneo Midnight')
FROM clientes c WHERE c.dni='71100016';
UPDATE clientes SET saldo=saldo+1000.00 WHERE dni='71100016';

-- Restaurar configuraciones normales
SET FOREIGN_KEY_CHECKS = 1;
SET UNIQUE_CHECKS = 1;
COMMIT;
SET AUTOCOMMIT = 1;