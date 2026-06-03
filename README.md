# 🎓 PUCE TI — Sistema KPI Automatizado

Sistema profesional de seguimiento KPI para el Departamento de Tecnología de la Información.

---

## 🏗️ Arquitectura

```
Vercel (Next.js)  →  Tu VPS Ubuntu (FastAPI)  →  PostgreSQL
     ↑                       ↓
  Técnicos              Cron Jobs
  Coordinador           Email automático
```

---

## 🚀 INSTALACIÓN PASO A PASO

### PASO 1 — Preparar tu VPS

```bash
# Conectarte a tu VPS
ssh root@IP_DE_TU_VPS

# Subir los archivos del proyecto
scp -r ./puce_kpi root@IP_DE_TU_VPS:/opt/

# Ejecutar el script de instalación automática
bash /opt/puce_kpi/deploy_vps.sh
```

### PASO 2 — Configurar el .env del backend

```bash
nano /opt/puce_kpi/backend/.env
```

Editar estos campos:
```
SMTP_PASSWORD=tu_password_de_correo_puce
EMAIL_COORDINADOR=tu_email@puce.edu.ec
EMAIL_DIRECTIVOS=director@puce.edu.ec
FRONTEND_URL=https://puce-ti-kpi.vercel.app  # cambia por tu URL de Vercel
```

Reiniciar el servicio:
```bash
systemctl restart pucekpi
```

### PASO 3 — Obtener SSL (HTTPS gratis)

```bash
# Primero apunta tu dominio a la IP del VPS en tu DNS
certbot --nginx -d api.tu-dominio.com
```

### PASO 4 — Desplegar el Frontend en Vercel

```bash
# Instalar Vercel CLI
npm i -g vercel

# En la carpeta frontend
cd /opt/puce_kpi/frontend
npm install

# Desplegar (primera vez)
vercel

# Configurar variable de entorno en Vercel:
# NEXT_PUBLIC_API_URL = https://api.tu-dominio.com
```

O usa la interfaz web de Vercel:
1. Ir a vercel.com → New Project
2. Importar desde GitHub (sube el repo primero)
3. Framework: Next.js
4. Add Environment Variable: `NEXT_PUBLIC_API_URL` = `https://api.tu-dominio.com`
5. Deploy ✅

---

## 📁 Estructura del Proyecto

```
puce_kpi/
├── backend/
│   ├── main.py                    # Entrada FastAPI
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py            # Login / JWT
│   │   │   ├── kpis.py            # CRUD KPIs + Dashboard
│   │   │   └── usuarios.py        # Usuarios + Reportes
│   │   ├── models/
│   │   │   ├── usuario.py         # Tabla usuarios
│   │   │   ├── kpi.py             # Tabla KPIs
│   │   │   └── reporte.py         # Tabla reportes
│   │   ├── services/
│   │   │   ├── kpi_service.py     # Lógica de negocio KPIs
│   │   │   ├── reporte_service.py # Generación Excel y PDF
│   │   │   ├── email_service.py   # Envío automático de emails
│   │   │   └── scheduler.py      # Cron jobs automáticos
│   │   └── core/
│   │       ├── config.py          # Variables de entorno
│   │       ├── database.py        # Conexión PostgreSQL
│   │       └── security.py        # JWT + hashing
│   └── scripts/
│       └── seed.py                # Crear usuarios iniciales
│
├── frontend/
│   ├── src/app/
│   │   ├── login/page.tsx         # Página de login
│   │   ├── dashboard/page.tsx     # Dashboard coordinador
│   │   └── tecnico/page.tsx       # Portal técnico
│   └── src/lib/
│       └── api.ts                 # Cliente HTTP tipado
│
└── deploy_vps.sh                  # Script instalación VPS
```

---

## ⚙️ Automatización incluida

| Job | Cuándo | Qué hace |
|-----|--------|----------|
| Reporte mensual | 1ro de cada mes, 7:00 AM | Genera PDF+Excel y envía email con los KPIs del mes anterior |
| Recordatorio diario | Lun-Vie 5:00 PM | Notifica al coordinador si algún técnico no registró actividades |

---

## 👥 Usuarios del sistema

| Usuario | Rol | Puede hacer |
|---------|-----|-------------|
| Coordinador (tú) | admin | Ver todo, gestionar usuarios, descargar reportes, enviar emails |
| Técnicos | tecnico | Registrar y ver sus propios KPIs |

Credenciales iniciales (cambiarlas inmediatamente):
- Coordinador: `coordinador@puce.edu.ec` / `Admin2026!`
- Técnicos: `nombre@puce.edu.ec` / `Puce2026!`

---

## 🔌 API Endpoints

Documentación interactiva disponible en: `https://api.tu-dominio.com/docs`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/auth/login` | Login |
| GET | `/api/kpis/dashboard` | Dashboard completo |
| POST | `/api/kpis` | Crear KPI |
| GET | `/api/kpis` | Listar KPIs (filtrable) |
| GET | `/api/reportes/descargar/excel?mes=6&anio=2026` | Descargar Excel |
| GET | `/api/reportes/descargar/pdf?mes=6&anio=2026` | Descargar PDF |
| POST | `/api/reportes/enviar?mes=6&anio=2026` | Enviar email |

---

## 🛠️ Comandos útiles en el VPS

```bash
# Ver logs en tiempo real
journalctl -u pucekpi -f

# Reiniciar el servicio
systemctl restart pucekpi

# Ver estado
systemctl status pucekpi

# Generar reporte manualmente
curl -X POST "http://localhost:8000/api/reportes/enviar?mes=6&anio=2026" \
  -H "Authorization: Bearer TU_TOKEN"
```
