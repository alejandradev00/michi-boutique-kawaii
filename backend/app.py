
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from psycopg.rows import dict_row
from database import get_connection

# Directorio principal del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

app = Flask(__name__)

# Mostrar la pagina principal de la tienda
@app.route("/", methods=["GET"])
def inicio():
    return send_from_directory(BASE_DIR, "index.html")


# Cargar los estilos del frontend
@app.route("/styles.css", methods=["GET"])
def estilos():
    return send_from_directory(BASE_DIR, "styles.css")

# 1. Verificar el funcionamiento del backend
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "project": "Michi Boutique Kawaii",
        "message": "Backend funcionando correctamente"
    }), 200


# 2. Verificar la conexion con PostgreSQL
@app.route("/api/db-health", methods=["GET"])
def db_health():
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()

        return jsonify({
            "status": "ok",
            "database": "PostgreSQL",
            "provider": "Neon",
            "message": "Conexion exitosa con la base de datos"
        }), 200

    except Exception:
        app.logger.exception("Error de conexion")
        return jsonify({
            "status": "error",
            "message": "No se pudo conectar con la base de datos"
        }), 503


# 3. Obtener todas las categorias
@app.route("/api/categorias", methods=["GET"])
def obtener_categorias():
    try:
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute("""
                    SELECT id_categoria, nombre, descripcion
                    FROM categoria
                    ORDER BY id_categoria
                """)

                categorias = cursor.fetchall()

        return jsonify({
            "status": "ok",
            "total": len(categorias),
            "categorias": categorias
        }), 200

    except Exception:
        app.logger.exception("Error al consultar categorias")
        return jsonify({
            "status": "error",
            "message": "No se pudieron obtener las categorias"
        }), 500


# 4. Obtener productos y filtrar por categoria
@app.route("/api/productos", methods=["GET"])
def obtener_productos():

    categoria = request.args.get("categoria")

    if categoria is not None:
        try:
            categoria = int(categoria)
            if not 1 <= categoria <= 2147483647:
                raise ValueError
        except ValueError:
            return jsonify({
                "status": "error",
                "message": "Categoria invalida"
            }), 400

    try:
        consulta = """
            SELECT
                p.id_producto,
                p.id_categoria,
                p.nombre,
                p.descripcion,
                p.precio,
                p.stock,
                p.imagen_url,
                c.nombre AS categoria
            FROM producto p
            INNER JOIN categoria c
                ON p.id_categoria = c.id_categoria
            WHERE p.activo = TRUE
        """

        parametros = []

        if categoria is not None:
            consulta += " AND p.id_categoria = %s"
            parametros.append(categoria)

        consulta += " ORDER BY p.id_producto"

        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute(consulta, parametros)
                productos = cursor.fetchall()

        return jsonify({
            "status": "ok",
            "total": len(productos),
            "productos": productos
        }), 200

    except Exception:
        app.logger.exception("Error al consultar productos")
        return jsonify({
            "status": "error",
            "message": "No se pudieron obtener los productos"
        }), 500


# 5. Obtener un producto por su identificador
@app.route("/api/productos/<int:id_producto>", methods=["GET"])
def obtener_producto(id_producto):

    if not 1 <= id_producto <= 2147483647:
        return jsonify({
            "status": "error",
            "message": "Producto no encontrado"
        }), 404

    try:
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute("""
                    SELECT
                        p.id_producto,
                        p.id_categoria,
                        p.nombre,
                        p.descripcion,
                        p.precio,
                        p.stock,
                        p.imagen_url,
                        c.nombre AS categoria
                    FROM producto p
                    INNER JOIN categoria c
                        ON p.id_categoria = c.id_categoria
                    WHERE p.id_producto = %s
                        AND p.activo = TRUE
                """, (id_producto,))

                producto = cursor.fetchone()

        if producto is None:
            return jsonify({
                "status": "error",
                "message": "Producto no encontrado"
            }), 404

        return jsonify({
            "status": "ok",
            "producto": producto
        }), 200

    except Exception:
        app.logger.exception("Error al consultar producto")
        return jsonify({
            "status": "error",
            "message": "No se pudo obtener el producto"
        }), 500


# 6. Validar los datos de un pedido
def validar_pedido(datos):
    if not isinstance(datos, dict):
        return "Datos del pedido invalidos"

    cliente = datos.get("cliente")
    productos = datos.get("productos")

    if not isinstance(cliente, dict):
        return "Datos del cliente obligatorios"

    campos = {
        "nombre": 100,
        "email": 120,
        "telefono": 20,
        "direccion": 200,
        "comuna": 60
    }

    for campo, maximo in campos.items():
        valor = cliente.get(campo)

        if not isinstance(valor, str) or not valor.strip():
            return f"El campo {campo} es obligatorio"

        if len(valor.strip()) > maximo:
            return f"El campo {campo} es demasiado largo"

    if cliente.get("acepta_terminos") is not True:
        return "Debe aceptar los terminos y condiciones"

    if not isinstance(productos, list) or not productos:
        return "El carrito esta vacio"

    ids = set()

    for producto in productos:
        if not isinstance(producto, dict):
            return "Producto invalido"

        id_producto = producto.get("id_producto")
        cantidad = producto.get("cantidad")

        if type(id_producto) is not int:
            return "Identificador de producto invalido"

        if not 1 <= id_producto <= 2147483647:
            return "Identificador de producto invalido"

        if type(cantidad) is not int:
            return "Cantidad invalida"

        if not 1 <= cantidad <= 99:
            return "La cantidad debe estar entre 1 y 99"

        if id_producto in ids:
            return "Existen productos duplicados"

        ids.add(id_producto)

    return None

# 7. Registrar un pedido
@app.route("/api/pedidos", methods=["POST"])
def crear_pedido():

    datos = request.get_json(silent=True)

    error = validar_pedido(datos)

    if error:
        return jsonify({
            "status": "error",
            "message": error
        }), 400

    try:
        total = 0
        detalles = []
        cliente = datos["cliente"]

        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cursor:

                # Validar productos y bloquear filas
                for item in sorted(
                    datos["productos"],
                    key=lambda p: p["id_producto"]
                ):

                    id_producto = item["id_producto"]
                    cantidad = item["cantidad"]

                    cursor.execute("""
                        SELECT id_producto, nombre, precio, stock
                        FROM producto
                        WHERE id_producto = %s
                        AND activo = TRUE
                        FOR UPDATE
                    """, (id_producto,))

                    producto = cursor.fetchone()

                    if producto is None:
                        return jsonify({
                            "status": "error",
                            "message": "Producto no encontrado",
                            "id_producto": id_producto
                        }), 404

                    if cantidad > producto["stock"]:
                        return jsonify({
                            "status": "error",
                            "message": "Stock insuficiente",
                            "producto": producto["nombre"],
                            "stock_disponible": producto["stock"],
                            "cantidad_solicitada": cantidad
                        }), 409

                    subtotal = producto["precio"] * cantidad
                    total += subtotal

                    detalles.append({
                        "id_producto": id_producto,
                        "nombre": producto["nombre"],
                        "cantidad": cantidad,
                        "precio_unitario": producto["precio"],
                        "subtotal": subtotal
                    })

                # Validar limite del total en PostgreSQL
                if total > 2147483647:
                    return jsonify({
                        "status": "error",
                        "message": "El total supera el limite permitido"
                    }), 400

                # Registrar o identificar cliente
                cursor.execute("""
                    INSERT INTO cliente (
                        nombre,
                        email,
                        telefono,
                        direccion,
                        comuna,
                        acepta_terminos
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (email)
                    DO UPDATE SET email = EXCLUDED.email
                    RETURNING id_cliente
                """, (
                    cliente["nombre"].strip(),
                    cliente["email"].strip().lower(),
                    cliente["telefono"].strip(),
                    cliente["direccion"].strip(),
                    cliente["comuna"].strip(),
                    cliente["acepta_terminos"]
                ))

                id_cliente = cursor.fetchone()["id_cliente"]

                # Registrar pedido
                cursor.execute("""
                    INSERT INTO pedido (
                        id_cliente,
                        estado,
                        total
                    )
                    VALUES (%s, %s, %s)
                    RETURNING id_pedido
                """, (
                    id_cliente,
                    "pendiente",
                    total
                ))

                id_pedido = cursor.fetchone()["id_pedido"]

                # Registrar detalles y descontar stock
                for detalle in detalles:

                    cursor.execute("""
                        INSERT INTO detalle_pedido (
                            id_pedido,
                            id_producto,
                            cantidad,
                            precio_unitario,
                            subtotal
                        )
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        id_pedido,
                        detalle["id_producto"],
                        detalle["cantidad"],
                        detalle["precio_unitario"],
                        detalle["subtotal"]
                    ))

                    cursor.execute("""
                        UPDATE producto
                        SET stock = stock - %s
                        WHERE id_producto = %s
                    """, (
                        detalle["cantidad"],
                        detalle["id_producto"]
                    ))

        return jsonify({
            "status": "ok",
            "message": "Pedido registrado correctamente",
            "id_pedido": id_pedido,
            "id_cliente": id_cliente,
            "estado": "pendiente",
            "total": total,
            "productos": detalles
        }), 201

    except Exception:
        app.logger.exception("Error al registrar pedido")

        return jsonify({
            "status": "error",
            "message": "No se pudo registrar el pedido"
        }), 500

# Ejecutar el servidor local
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)