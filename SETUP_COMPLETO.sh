#!/bin/bash
# ╔══════════════════════════════════════════════════════════════════════╗
# ║  GUÍA COMPLETA: Git → GitHub → VPS con Docker                       ║
# ║  Repo: https://github.com/KernelXOS/departamentoTI                  ║
# ║  Ejecuta cada bloque en orden                                        ║
# ╚══════════════════════════════════════════════════════════════════════╝

# ════════════════════════════════════════════════════════════════════════
# PARTE 1 — EN TU COMPUTADORA (primera vez)
# ════════════════════════════════════════════════════════════════════════

# 1.1 Entrar a la carpeta del proyecto
cd puce_kpi

# 1.2 Inicializar Git y conectar al repo de GitHub
git init
git branch -M main
git remote add origin https://github.com/KernelXOS/departamentoTI.git

# 1.3 Primer commit con todo el código
git add .
git commit -m "feat: sistema KPI PUCE TI - FastAPI + Next.js + Docker"

# 1.4 Subir a GitHub
git push -u origin main

# ✅ Listo - ya está el código en GitHub
# Verifica en: https://github.com/KernelXOS/departamentoTI


# ════════════════════════════════════════════════════════════════════════
# PARTE 2 — EN TU VPS (solo la primera vez)
# ════════════════════════════════════════════════════════════════════════

# 2.1 Conectarte al VPS
ssh tu_usuario@IP_DE_TU_VPS

# 2.2 Instalar Docker (si no lo tienes)
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
newgrp docker

# 2.3 Crear usuario para el proyecto (buena práctica)
sudo useradd -m -s /bin/bash pucekpi
sudo usermod -aG docker pucekpi
sudo su - pucekpi

# 2.4 Clonar el repo en el VPS
git clone https://github.com/KernelXOS/departamentoTI.git puce_kpi
cd puce_kpi

# 2.5 Crear los archivos .env con tus datos reales
#     (NUNCA van en Git, se crean manualmente en el servidor)
cp .env.production.example .env.production

# Editar con tus datos:
nano .env.production
# → Cambia POSTGRES_PASSWORD por una password segura
# → Cambia SECRET_KEY (genera con: openssl rand -hex 32)
# → Pon tus datos de correo SMTP

# Copiar el .env al backend
cp backend/.env.example backend/.env
nano backend/.env
# → Mismos datos que .env.production

# 2.6 Crear la red de Docker para Nginx Proxy Manager
#     (si ya tienes NPM corriendo, esta red ya existe)
docker network create npm_proxy_network 2>/dev/null || echo "Red ya existe"

# 2.7 Levantar todo el stack
docker compose -f docker-compose.yml up -d --build

# 2.8 Verificar que levantó bien
docker compose ps
docker compose logs backend --tail=20

# 2.9 Crear las tablas y usuarios iniciales
docker compose exec backend python scripts/seed.py

# ✅ El sistema ya está corriendo en el VPS


# ════════════════════════════════════════════════════════════════════════
# PARTE 3 — CONFIGURAR NGINX PROXY MANAGER
# ════════════════════════════════════════════════════════════════════════

# Si NO tienes NPM todavía, instalarlo:
cat > /tmp/npm-compose.yml << 'NPMEOF'
version: "3.9"
services:
  npm:
    image: jc21/nginx-proxy-manager:latest
    container_name: nginx_proxy_manager
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
      - "81:81"     # Panel de administración NPM
    volumes:
      - npm_data:/data
      - npm_letsencrypt:/etc/letsencrypt
    networks:
      - npm_proxy_network

volumes:
  npm_data:
  npm_letsencrypt:

networks:
  npm_proxy_network:
    name: npm_proxy_network
    driver: bridge
NPMEOF

docker compose -f /tmp/npm-compose.yml up -d

# Acceder al panel NPM: http://IP_VPS:81
# Usuario inicial: admin@example.com / changeme

# En NPM agregar 2 proxy hosts:
#
# Host 1 — Frontend:
#   Domain:          kpi.puce.edu.ec
#   Forward Host:    puce_kpi_frontend
#   Forward Port:    3000
#   SSL:             Let's Encrypt ✅ (Force SSL ✅)
#
# Host 2 — Backend API:
#   Domain:          api.kpi.puce.edu.ec
#   Forward Host:    puce_kpi_backend
#   Forward Port:    8000
#   SSL:             Let's Encrypt ✅ (Force SSL ✅)
#
# ⚠️  Asegúrate que tu DNS apunta kpi.puce.edu.ec → IP del VPS


# ════════════════════════════════════════════════════════════════════════
# PARTE 4 — CONFIGURAR GITHUB ACTIONS (deploy automático)
# ════════════════════════════════════════════════════════════════════════

# 4.1 Generar clave SSH SOLO para el deploy (en tu computadora local)
ssh-keygen -t ed25519 -C "github-actions-puce-kpi" -f ~/.ssh/puce_kpi_deploy

# Esto crea 2 archivos:
#   ~/.ssh/puce_kpi_deploy       ← clave PRIVADA (va en GitHub Secrets)
#   ~/.ssh/puce_kpi_deploy.pub   ← clave PÚBLICA (va en el VPS)

# 4.2 Agregar la clave PÚBLICA al VPS
ssh-copy-id -i ~/.ssh/puce_kpi_deploy.pub pucekpi@IP_DE_TU_VPS
# O manualmente:
# cat ~/.ssh/puce_kpi_deploy.pub
# → Copiar el contenido
# → En el VPS: echo "CONTENIDO_COPIADO" >> /home/pucekpi/.ssh/authorized_keys

# 4.3 Copiar la clave PRIVADA
cat ~/.ssh/puce_kpi_deploy
# → Copiar TODO el contenido (incluyendo -----BEGIN... y -----END...)

# 4.4 Ir a GitHub → Settings → Secrets and variables → Actions
#     Agregar estos 4 secrets:
#
#   VPS_HOST    →  IP o dominio de tu VPS  (ej: 192.168.1.100)
#   VPS_USER    →  pucekpi
#   VPS_SSH_KEY →  [pegar la clave privada completa]
#   VPS_PORT    →  22  (o el puerto SSH que uses)
#
# URL directa:
# https://github.com/KernelXOS/departamentoTI/settings/secrets/actions


# ════════════════════════════════════════════════════════════════════════
# PARTE 5 — FLUJO DE TRABAJO DIARIO (después de la configuración)
# ════════════════════════════════════════════════════════════════════════

# En tu computadora, cuando hagas cambios:
git add .
git commit -m "fix: descripción del cambio"
git push origin main

# → GitHub Actions detecta el push automáticamente
# → Se conecta al VPS por SSH
# → Hace git pull + docker build + docker restart
# → En ~60 segundos el cambio está en producción
# → Puedes ver el progreso en:
#    https://github.com/KernelXOS/departamentoTI/actions


# ════════════════════════════════════════════════════════════════════════
# COMANDOS ÚTILES EN EL VPS
# ════════════════════════════════════════════════════════════════════════

# Ver estado de los contenedores
docker compose ps

# Ver logs en tiempo real
docker compose logs -f backend
docker compose logs -f frontend

# Reiniciar un servicio
docker compose restart backend

# Entrar al contenedor del backend
docker compose exec backend bash

# Ver la base de datos desde el contenedor
docker compose exec postgres psql -U puce_user -d puce_kpi_db

# Backup manual de la base de datos
docker compose exec postgres pg_dump -U puce_user puce_kpi_db > backup_$(date +%Y%m%d).sql

# Actualizar manualmente (sin esperar GitHub Actions)
git pull && docker compose up -d --build backend frontend
