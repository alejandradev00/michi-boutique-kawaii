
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
