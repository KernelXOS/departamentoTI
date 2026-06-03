from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.database import Base, engine
from app.api.auth import router as auth_router
from app.api.kpis import router as kpis_router
from app.api.usuarios import usuarios_router, reportes_router
from app.services.scheduler import iniciar_scheduler

# Crear tablas al arrancar
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    if settings.ENVIRONMENT == "production":
        iniciar_scheduler()
    print(f"🚀 PUCE KPI API arriba — {settings.ENVIRONMENT}")
    yield
    # Shutdown
    from app.services.scheduler import scheduler
    if scheduler.running:
        scheduler.shutdown()

app = FastAPI(
    title="PUCE TI — Sistema KPI",
    description="API para el sistema de seguimiento KPI del Departamento TI",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — permite el frontend de Vercel
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:3000",
        "http://localhost:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar rutas
app.include_router(auth_router,      prefix="/api")
app.include_router(kpis_router,      prefix="/api")
app.include_router(usuarios_router,  prefix="/api")
app.include_router(reportes_router,  prefix="/api")

@app.get("/")
async def root():
    return {"sistema": "PUCE TI KPI", "version": "1.0.0", "estado": "activo"}

@app.get("/health")
async def health():
    return {"status": "ok"}
