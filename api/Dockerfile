# ---- Servicio API (Python Flask) ----
FROM python:3.12-slim

# Evita archivos .pyc y salida bufferizada (logs en tiempo real en docker logs)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Se instalan primero las dependencias para aprovechar la caché de capas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código fuente y datos simulados
COPY src/ .

# Buena práctica de seguridad: ejecutar como usuario sin privilegios
RUN useradd --create-home --uid 1001 appuser
USER appuser

# Puerto interno (no se publica en el anfitrión; lo define compose con "expose")
EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
