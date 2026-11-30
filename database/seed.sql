
-- Michi Boutique Kawaii
-- Carga inicial de categorias y productos

BEGIN;

-- 1. Categorias

INSERT INTO categoria (nombre, descripcion)
VALUES
    ('Comida', 'Alimentos y premios para gatos'),
    ('Juguetes', 'Juguetes y accesorios de entretenimiento'),
    ('Camas y rascadores', 'Productos de descanso y rascadores'),
    ('Accesorios', 'Collares y accesorios para gatos')
ON CONFLICT (nombre) DO NOTHING;

-- 2. Productos

INSERT INTO producto (
    id_categoria,
    nombre,
    descripcion,
    precio,
    stock,
    stock_minimo,
    activo
)
SELECT
    c.id_categoria,
    p.nombre,
    p.descripcion,
    p.precio,
    p.stock,
    3,
    TRUE
FROM (
    VALUES
    (
        'Comida',
        'Snacks Sushi Kawaii',
        'Premios con forma de sushi sabor salmon.',
        7990, 30
    ),
    (
        'Juguetes',
        'Pelotitas Mochi',
        'Set de 3 pelotitas suaves con cascabel en colores pastel.',
        9500, 25
    ),
    (
        'Camas y rascadores',
        'Cama Nube Dormilona',
        'Camita acolchada en forma de nube, suave y lavable.',
        29900, 10
    ),
    (
        'Accesorios',
        'Collar Fresita',
        'Collar ajustable con lazo y cascabel de fresa.',
        12000, 20
    ),
    (
        'Camas y rascadores',
        'Rascador Torre Arcoíris',
        'Torre de 3 niveles con casita, plataformas y juguete colgante.',
        44000, 8
    ),
    (
        'Juguetes',
        'Caña Estrellita Mágica',
        'Caña con plumas y estrellita brillante.',
        6500, 25
    )
,
    ('Comida', 'Galletitas Patitas', 'Galletitas crujientes para gatos.', 3990, 25),
    ('Comida', 'Snack Atún Estelar', 'Premios de atún.', 4990, 30),
    ('Comida', 'Bocaditos Pollo Mochi', 'Premios de pollo.', 4590, 25),
    ('Comida', 'Paté Salmón Sakura', 'Alimento húmedo de salmón.', 2490, 40),
    ('Comida', 'Crema Michi', 'Snack cremoso para gatos.', 3490, 35),
    ('Comida', 'Mix Premios Neko', 'Surtido de premios.', 6990, 20),
    ('Comida', 'Paté Pollo Luna', 'Alimento húmedo de pollo.', 2490, 35),
    ('Juguetes', 'Ratón Pastel', 'Ratón de tela para jugar.', 3990, 25),
    ('Juguetes', 'Túnel Sakura', 'Túnel plegable para gatos.', 14990, 12),
    ('Juguetes', 'Pez Saltarín', 'Pez de tela para juegos.', 5990, 20),
    ('Juguetes', 'Pelota Arcoíris', 'Pelota ligera de colores.', 2990, 30),
    ('Juguetes', 'Mariposa Kawaii', 'Juguete de persecución.', 4990, 20),
    ('Juguetes', 'Varita Luna', 'Varita con cintas.', 5990, 20),
    ('Camas y rascadores', 'Cama Donut Rosa', 'Cama circular acolchada.', 24990, 12),
    ('Camas y rascadores', 'Casita Neko', 'Refugio suave para descanso.', 32990, 10),
    ('Camas y rascadores', 'Rascador Sakura', 'Rascador de cartón.', 9990, 18),
    ('Camas y rascadores', 'Manta Estrellada', 'Manta suave para gatos.', 8990, 20),
    ('Camas y rascadores', 'Hamaca Michi', 'Hamaca para descanso.', 19990, 10),
    ('Accesorios', 'Collar Luna', 'Collar ajustable.', 7990, 20),
    ('Accesorios', 'Plato Corazón', 'Plato para alimento.', 6990, 20),
    ('Accesorios', 'Cepillo Neko', 'Cepillo para pelaje.', 5990, 20),
    ('Accesorios', 'Bandana Sakura', 'Bandana de tela.', 4990, 20),
    ('Accesorios', 'Bebedero Pastel', 'Recipiente para agua.', 8990, 15),
    ('Accesorios', 'Transportadora Mochi', 'Bolso transportador para gatos.', 29990, 8)
) AS p(categoria, nombre, descripcion, precio, stock)
INNER JOIN categoria c
    ON c.nombre = p.categoria
WHERE NOT EXISTS (
    SELECT 1
    FROM producto existente
    WHERE existente.nombre = p.nombre
    AND existente.id_categoria = c.id_categoria
);

COMMIT;
