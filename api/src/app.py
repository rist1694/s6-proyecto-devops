"""API del catálogo de documentos (datos simulados).

Endpoints:
  GET /health               -> estado del servicio
  GET /api/documentos       -> catálogo completo (admite ?categoria=<id>)
  GET /api/categorias       -> categorías disponibles
"""
import json
import os
import socket
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, request

# Ruta del archivo de datos simulados (configurable por variable de entorno).
DATA_FILE = Path(os.getenv("DATA_FILE", Path(__file__).parent / "documentos.json"))
APP_ENV = os.getenv("APP_ENV", "development")

app = Flask(__name__)
app.json.ensure_ascii = False  # permite tildes y ñ en la respuesta JSON


def cargar_datos():
    """Lee el catálogo simulado desde el archivo JSON."""
    with open(DATA_FILE, encoding="utf-8") as archivo:
        return json.load(archivo)


@app.get("/health")
def health():
    """Comprobación de estado usada por Docker, Nginx y el pipeline."""
    return jsonify(
        status="ok",
        service="api",
        entorno=APP_ENV,
        host=socket.gethostname(),  # id del contenedor: evidencia de comunicación
        timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


@app.get("/api/categorias")
def categorias():
    datos = cargar_datos()
    return jsonify(categorias=datos["categorias"], total=len(datos["categorias"]))


@app.get("/api/documentos")
def documentos():
    """Devuelve el catálogo; permite filtrar por categoría (?categoria=ti)."""
    datos = cargar_datos()
    lista = datos["documentos"]
    categoria = request.args.get("categoria")
    if categoria:
        validas = {c["id"] for c in datos["categorias"]}
        if categoria not in validas:
            return jsonify(error="Categoría no existe", categorias_validas=sorted(validas)), 404
        lista = [d for d in lista if d["categoria"] == categoria]
    return jsonify(catalogo=datos["catalogo"], total=len(lista), documentos=lista)


if __name__ == "__main__":
    # Solo para desarrollo local sin Docker. En el contenedor se usa gunicorn.
    app.run(host="0.0.0.0", port=int(os.getenv("API_PORT", "5000")))
