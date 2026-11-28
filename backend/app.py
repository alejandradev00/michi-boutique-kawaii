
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


# Ejecutar el servidor local
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
