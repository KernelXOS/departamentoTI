#!/bin/bash
# ╔══════════════════════════════════════════════════════════════╗
# ║   PUCE TI KPI — Script de instalación en VPS Ubuntu         ║
# ║   Ejecutar como root: bash deploy_vps.sh                    ║
# ╚══════════════════════════════════════════════════════════════╝
set -e

echo "🚀 Instalando PUCE TI KPI en VPS..."

# ── 1. Actualizar sistema ───────────────────────────────────────
apt-get update -y && apt-get upgrade -y
apt-get install -y python3 python3-pip python3-venv postgresql postgresql-contrib \
                   nginx certbot python3-certbot-nginx git curl

# ── 2. Instalar Node.js 20 ─────────────────────────────────────
curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
apt-get install -y nodejs

# ── 3. Crear usuario del sistema ───────────────────────────────
useradd -m -s /bin/bash pucekpi 2>/dev/null || true

# ── 4. Configurar PostgreSQL ───────────────────────────────────
DB_PASS=$(openssl rand -base64 20 | tr -d "=+/")
sudo -u postgres psql <<SQL
CREATE USER puce_user WITH PASSWORD '$DB_PASS';
CREATE DATABASE puce_kpi_db OWNER puce_user;
GRANT ALL PRIVILEGES ON DATABASE puce_kpi_db TO puce_user;
SQL
echo "✅ PostgreSQL configurado. Password DB: $DB_PASS"

# ── 5. Clonar proyecto ─────────────────────────────────────────
# Si usas Git, descomentar:
# cd /opt && git clone https://github.com/TU_USUARIO/puce-ti-kpi.git
# Por ahora asumimos que los archivos ya están en /opt/puce_kpi

mkdir -p /opt/puce_kpi
mkdir -p /var/puce_kpi/reportes
chown -R pucekpi:pucekpi /var/puce_kpi

# ── 6. Configurar Backend Python ──────────────────────────────
cd /opt/puce_kpi/backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Generar .env
SECRET_KEY=$(openssl rand -hex 32)
cat > .env <<ENV
DATABASE_URL=postgresql://puce_user:${DB_PASS}@localhost:5432/puce_kpi_db
SECRET_KEY=${SECRET_KEY}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
SMTP_HOST=mail.puce.edu.ec
SMTP_PORT=587
SMTP_USER=ti-kpi@puce.edu.ec
SMTP_PASSWORD=CAMBIAR_ESTO
EMAIL_FROM=ti-kpi@puce.edu.ec
EMAIL_FROM_NAME=Sistema KPI PUCE TI
EMAIL_COORDINADOR=coordinador@puce.edu.ec
EMAIL_DIRECTIVOS=directivos@puce.edu.ec
FRONTEND_URL=https://puce-ti-kpi.vercel.app
ENVIRONMENT=production
REPORTS_DIR=/var/puce_kpi/reportes
ENV

echo "✅ Backend configurado"

# Crear tablas y datos iniciales
python3 scripts/seed.py
echo "✅ Base de datos inicializada"

# ── 7. Servicio systemd para FastAPI ──────────────────────────
cat > /etc/systemd/system/pucekpi.service <<UNIT
[Unit]
Description=PUCE TI KPI - FastAPI Backend
After=network.target postgresql.service

[Service]
Type=simple
User=pucekpi
WorkingDirectory=/opt/puce_kpi/backend
Environment="PATH=/opt/puce_kpi/backend/.venv/bin"
ExecStart=/opt/puce_kpi/backend/.venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000 --workers 2
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
UNIT

systemctl daemon-reload
systemctl enable pucekpi
systemctl start pucekpi
echo "✅ Servicio systemd activo"

# ── 8. Nginx como proxy reverso ────────────────────────────────
cat > /etc/nginx/sites-available/pucekpi <<NGINX
server {
    listen 80;
    server_name api.TU_DOMINIO.com;

    location / {
        proxy_pass         http://127.0.0.1:8000;
        proxy_set_header   Host \$host;
        proxy_set_header   X-Real-IP \$remote_addr;
        proxy_set_header   X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto \$scheme;
        proxy_read_timeout 60;
        client_max_body_size 10M;
    }
}
NGINX

ln -sf /etc/nginx/sites-available/pucekpi /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
echo "✅ Nginx configurado"

echo ""
echo "════════════════════════════════════════════════"
echo "✅  PUCE TI KPI instalado correctamente!"
echo "════════════════════════════════════════════════"
echo "  API:      http://TU_IP:8000"
echo "  Docs:     http://TU_IP:8000/docs"
echo "  DB Pass:  $DB_PASS  (guárdalo!)"
echo ""
echo "Próximos pasos:"
echo "  1. Editar /opt/puce_kpi/backend/.env con tus datos reales"
echo "  2. Cambiar TU_DOMINIO.com en nginx por tu dominio real"
echo "  3. Correr: certbot --nginx -d api.TU_DOMINIO.com"
echo "  4. Desplegar frontend en Vercel"
echo "════════════════════════════════════════════════"
