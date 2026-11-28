
from flask import Flask, jsonify
from database import get_connection

app = Flask(__name__)


# Verificar el funcionamiento del backend
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "project": "Michi Boutique Kawaii",
        "message": "Backend funcionando correctamente"
    }), 200


# Verificar la conexión con PostgreSQL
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
        return jsonify({
            "status": "error",
            "message": "No se pudo conectar con la base de datos"
        }), 503


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
