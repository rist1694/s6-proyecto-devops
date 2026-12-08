# ---- Servicio frontend (Nginx) ----
FROM nginx:alpine

# Archivos estáticos de la interfaz
COPY src/ /usr/share/nginx/html/

# La configuración de Nginx (config/nginx.conf) se monta como volumen desde compose.yaml
EXPOSE 80
