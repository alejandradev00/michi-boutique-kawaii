from getpass import getpass
from werkzeug.security import generate_password_hash
from database import get_connection

usuario = input("Usuario: ").strip()
email = input("Correo: ").strip().lower()
password = getpass("Contrasena (minimo 12 caracteres): ")
if not 1 <= len(usuario) <= 50 or not 1 <= len(email) <= 120 or "@" not in email or not 12 <= len(password) <= 256:
    raise SystemExit("Datos invalidos")
if password != getpass("Repetir contrasena: "):
    raise SystemExit("Las contrasenas no coinciden")
with get_connection() as conn:
    with conn.cursor() as cursor:
        cursor.execute("INSERT INTO administrador (usuario, email, password_hash) VALUES (%s, %s, %s)", (usuario, email, generate_password_hash(password)))
print("Administrador creado")
