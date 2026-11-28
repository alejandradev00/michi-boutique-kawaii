
-- Michi Boutique Kawaii
-- Motor de base de datos: PostgreSQL
-- Creacion de tablas y relaciones

BEGIN;

-- 1. Tabla de categorias
CREATE TABLE categoria (
    id_categoria SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    descripcion VARCHAR(200)
);

-- 2. Tabla de productos
CREATE TABLE producto (
    id_producto SERIAL PRIMARY KEY,
    id_categoria INTEGER NOT NULL
        REFERENCES categoria(id_categoria),
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    precio INTEGER NOT NULL CHECK (precio > 0),
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    stock_minimo INTEGER NOT NULL DEFAULT 3
        CHECK (stock_minimo >= 0),
    imagen_url VARCHAR(255),
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en TIMESTAMP NOT NULL DEFAULT NOW()
);

-- 3. Tabla de clientes
CREATE TABLE cliente (
    id_cliente SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    telefono VARCHAR(20) NOT NULL,
    direccion VARCHAR(200) NOT NULL,
    comuna VARCHAR(60) NOT NULL,
    acepta_terminos BOOLEAN NOT NULL
        CHECK (acepta_terminos),
    fecha_consentimiento TIMESTAMP NOT NULL DEFAULT NOW()
);

-- 4. Tabla de pedidos
CREATE TABLE pedido (
    id_pedido SERIAL PRIMARY KEY,
    id_cliente INTEGER NOT NULL
        REFERENCES cliente(id_cliente),
    fecha TIMESTAMP NOT NULL DEFAULT NOW(),
    estado VARCHAR(20) NOT NULL DEFAULT 'pendiente'
        CHECK (estado IN (
            'pendiente',
            'confirmado',
            'enviado',
            'entregado',
            'cancelado'
        )),
    total INTEGER NOT NULL CHECK (total >= 0)
);

-- 5. Tabla de detalles de pedidos
CREATE TABLE detalle_pedido (
    id_detalle SERIAL PRIMARY KEY,
    id_pedido INTEGER NOT NULL
        REFERENCES pedido(id_pedido) ON DELETE CASCADE,
    id_producto INTEGER NOT NULL
        REFERENCES producto(id_producto),
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario INTEGER NOT NULL
        CHECK (precio_unitario > 0),
    subtotal INTEGER NOT NULL
        CHECK (subtotal = cantidad * precio_unitario),
    UNIQUE (id_pedido, id_producto)
);

-- 6. Tabla de administradores
CREATE TABLE administrador (
    id_admin SERIAL PRIMARY KEY,
    usuario VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    creado_en TIMESTAMP NOT NULL DEFAULT NOW()
);

-- 7. Indices
CREATE INDEX idx_producto_categoria
    ON producto(id_categoria);

CREATE INDEX idx_pedido_estado
    ON pedido(estado);

-- 8. Vista de alertas de stock minimo
CREATE VIEW v_alerta_stock AS
    SELECT id_producto, nombre, stock, stock_minimo
    FROM producto
    WHERE activo AND stock <= stock_minimo;

COMMIT;
