
from pathlib import Path
import os
import hmac
import secrets
from dotenv import load_dotenv
from datetime import timedelta
from functools import wraps
from flask import Flask, abort, jsonify, request, send_from_directory, session
from psycopg.rows import dict_row
if __package__:
    from .database import get_connection
else:
    from database import get_connection
from werkzeug.security import check_password_hash

# Directorio principal del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(Path(__file__).resolve().parent / ".env")

app = Flask(__name__)
if os.getenv("VERCEL") and not os.getenv("SECRET_KEY"):
    raise RuntimeError("SECRET_KEY no configurada")
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Strict",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "true" if os.getenv("VERCEL") else "false").lower() == "true",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
)


# Mostrar la pagina principal de la tienda
@app.route("/", methods=["GET"])
def inicio():
    return send_from_directory(BASE_DIR, "index.html")


# Cargar los estilos del frontend
@app.route("/styles.css", methods=["GET"])
def estilos():
    return send_from_directory(BASE_DIR, "styles.css")


# Servir las fotos de los productos: solo archivos .jpg dentro de images/
@app.route("/images/<nombre>", methods=["GET"])
def imagen_producto(nombre):
    if not nombre.endswith(".jpg"):
        abort(404)
    return send_from_directory(BASE_DIR / "images", nombre)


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


# 8. Autenticacion administrativa
def admin_requerido(func):
    @wraps(func)
    def protegido(*args, **kwargs):
        if not session.get("id_admin"):
            return jsonify(status="error", message="Sesion requerida"), 401
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            token = request.headers.get("X-CSRF-Token", "")
            if not hmac.compare_digest(token, session.get("csrf", "")) or not token:
                return jsonify(status="error", message="Token CSRF invalido"), 403
        return func(*args, **kwargs)
    return protegido


@app.get("/admin")
def admin_pagina():
    return send_from_directory(BASE_DIR, "admin.html")


@app.post("/api/admin/login")
def admin_login():
    if not app.secret_key:
        return jsonify(status="error", message="Falta configurar SECRET_KEY"), 503
    if not request.is_json:
        return jsonify(status="error", message="Se requiere JSON"), 415
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify(status="error", message="Datos invalidos"), 400
    usuario, password = datos.get("usuario"), datos.get("password")
    if not isinstance(usuario, str) or not isinstance(password, str) or not 1 <= len(usuario.strip()) <= 50 or not 1 <= len(password) <= 256:
        return jsonify(status="error", message="Credenciales invalidas"), 400
    try:
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute("SELECT id_admin, usuario, password_hash FROM administrador WHERE usuario = %s", (usuario.strip(),))
                admin = cursor.fetchone()
        if not admin or not check_password_hash(admin["password_hash"], password):
            return jsonify(status="error", message="Credenciales invalidas"), 401
        session.clear()
        session.permanent = True
        session["id_admin"] = admin["id_admin"]
        session["usuario"] = admin["usuario"]
        session["csrf"] = secrets.token_urlsafe(32)
        return jsonify(status="ok", usuario=admin["usuario"], csrf=session["csrf"])
    except Exception:
        app.logger.exception("Error de autenticacion")
        return jsonify(status="error", message="No se pudo iniciar sesion"), 500


@app.get("/api/admin/sesion")
@admin_requerido
def admin_sesion():
    return jsonify(status="ok", usuario=session["usuario"], csrf=session["csrf"])


@app.post("/api/admin/logout")
@admin_requerido
def admin_logout():
    session.clear()
    return jsonify(status="ok")


@app.get("/api/admin/resumen")
@admin_requerido
def admin_resumen():
    try:
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute("""SELECT
                    (SELECT COUNT(*) FROM producto WHERE activo) AS productos,
                    (SELECT COUNT(*) FROM pedido) AS pedidos,
                    (SELECT COUNT(*) FROM pedido WHERE estado = 'pendiente') AS pendientes,
                    (SELECT COUNT(*) FROM v_alerta_stock) AS alertas""")
                resumen = cursor.fetchone()
        return jsonify(status="ok", resumen=resumen)
    except Exception:
        app.logger.exception("Error de resumen administrativo")
        return jsonify(status="error", message="No se pudo cargar el resumen"), 500


@app.after_request
def admin_no_cache(response):
    if request.path.startswith("/api/admin/") or request.path == "/admin":
        response.headers["Cache-Control"] = "no-store"
    return response


# 9. Gestion administrativa
from psycopg.errors import ForeignKeyViolation, NumericValueOutOfRange


def error_admin(mensaje, codigo=400):
    return jsonify(status='error', message=mensaje), codigo


def operacion_admin(func):
    @wraps(func)
    def ejecutar(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ForeignKeyViolation:
            return error_admin('Categoria inexistente')
        except NumericValueOutOfRange:
            return error_admin('Valor numerico fuera de rango', 409)
        except Exception:
            app.logger.exception('Error administrativo')
            return error_admin('No se pudo completar la operacion', 500)
    return ejecutar


@app.get('/api/admin/productos')
@admin_requerido
@operacion_admin
def admin_productos():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as c:
            c.execute('SELECT p.*, c.nombre AS categoria FROM producto p JOIN categoria c USING (id_categoria) ORDER BY id_producto')
            productos = c.fetchall()
            c.execute('SELECT id_categoria, nombre FROM categoria ORDER BY nombre')
            categorias = c.fetchall()
    return jsonify(status='ok', productos=productos, categorias=categorias)


@app.post('/api/admin/productos')
@app.put('/api/admin/productos/<int:id_producto>')
@admin_requerido
@operacion_admin
def admin_guardar_producto(id_producto=None):
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        return error_admin('Datos invalidos')
    for campo, minimo in [('id_categoria',1),('precio',1),('stock',0),('stock_minimo',0)]:
        if type(d.get(campo)) is not int or not minimo <= d[campo] <= 2147483647:
            return error_admin('Valor invalido: '+campo)
    for campo, limite in [('nombre',100),('descripcion',5000),('imagen_url',255)]:
        if not isinstance(d.get(campo), str) or len(d[campo].strip()) > limite:
            return error_admin('Texto invalido: '+campo)
    if not d['nombre'].strip() or type(d.get('activo')) is not bool:
        return error_admin('Nombre y estado activo obligatorios')
    valores = tuple(d[k].strip() if isinstance(d[k],str) else d[k] for k in ('id_categoria','nombre','descripcion','precio','stock','stock_minimo','imagen_url','activo'))
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as c:
            if id_producto is None:
                c.execute('INSERT INTO producto (id_categoria,nombre,descripcion,precio,stock,stock_minimo,imagen_url,activo) VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id_producto', valores)
            else:
                if not 1 <= id_producto <= 2147483647:
                    return error_admin('Producto inexistente',404)
                anterior = d.get('stock_anterior')
                if type(anterior) is not int or not 0 <= anterior <= 2147483647:
                    return error_admin('Stock anterior obligatorio')
                c.execute('UPDATE producto SET id_categoria=%s,nombre=%s,descripcion=%s,precio=%s,stock=%s,stock_minimo=%s,imagen_url=%s,activo=%s WHERE id_producto=%s AND stock=%s RETURNING id_producto', valores+(id_producto,anterior))
            fila=c.fetchone()
            if not fila:
                return error_admin('Producto inexistente o stock cambiado; recarga y vuelve a editar',409)
    return jsonify(status='ok', **fila), 201 if id_producto is None else 200


@app.get('/api/admin/pedidos')
@admin_requerido
@operacion_admin
def admin_pedidos():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as c:
            c.execute('SELECT p.*, c.nombre AS cliente, c.email FROM pedido p JOIN cliente c USING (id_cliente) ORDER BY id_pedido DESC')
            filas=c.fetchall()
    return jsonify(status='ok', pedidos=filas)


@app.get('/api/admin/pedidos/<int:id_pedido>')
@admin_requerido
@operacion_admin
def admin_detalle(id_pedido):
    if not 1 <= id_pedido <= 2147483647:
        return error_admin('Pedido inexistente',404)
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as c:
            c.execute('SELECT p.*, c.nombre AS cliente,c.email,c.telefono,c.direccion,c.comuna FROM pedido p JOIN cliente c USING (id_cliente) WHERE id_pedido=%s',(id_pedido,))
            pedido=c.fetchone()
            if not pedido:
                return error_admin('Pedido inexistente',404)
            c.execute('SELECT d.*, p.nombre FROM detalle_pedido d JOIN producto p USING (id_producto) WHERE id_pedido=%s ORDER BY id_detalle',(id_pedido,))
            detalles=c.fetchall()
    return jsonify(status='ok', pedido=pedido, detalles=detalles)


TRANSICIONES={'pendiente':('confirmado','cancelado'),'confirmado':('enviado','cancelado'),'enviado':('entregado',),'entregado':(),'cancelado':()}

@app.patch('/api/admin/pedidos/<int:id_pedido>')
@admin_requerido
@operacion_admin
def admin_estado(id_pedido):
    d=request.get_json(silent=True)
    nuevo=d.get('estado') if isinstance(d,dict) else None
    if not isinstance(nuevo,str) or nuevo not in TRANSICIONES:
        return error_admin('Estado invalido')
    if not 1 <= id_pedido <= 2147483647:
        return error_admin('Pedido inexistente',404)
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as c:
            c.execute('SELECT estado FROM pedido WHERE id_pedido=%s FOR UPDATE',(id_pedido,))
            fila=c.fetchone()
            if not fila:
                return error_admin('Pedido inexistente',404)
            actual=fila['estado']
            if nuevo == actual:
                return jsonify(status='ok', estado=actual)
            if nuevo not in TRANSICIONES[actual]:
                return error_admin('Cambio de estado no permitido',409)
            if nuevo == 'cancelado':
                c.execute('SELECT id_producto,cantidad FROM detalle_pedido WHERE id_pedido=%s ORDER BY id_producto',(id_pedido,))
                for item in c.fetchall():
                    c.execute('UPDATE producto SET stock=stock+%s WHERE id_producto=%s',(item['cantidad'],item['id_producto']))
            c.execute('UPDATE pedido SET estado=%s WHERE id_pedido=%s',(nuevo,id_pedido))
    return jsonify(status='ok', estado=nuevo)


@app.get('/api/admin/alertas')
@admin_requerido
@operacion_admin
def admin_alertas():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as c:
            c.execute('SELECT * FROM v_alerta_stock ORDER BY stock,id_producto')
            filas=c.fetchall()
    return jsonify(status='ok', alertas=filas)


# Ejecutar el servidor local
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)