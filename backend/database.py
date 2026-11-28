
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

# Cargar las variables de entorno
load_dotenv(Path(__file__).resolve().parent / ".env")


def get_connection():
    """Establecer una conexión con PostgreSQL."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL no configurada")

    return psycopg.connect(database_url, connect_timeout=10)
