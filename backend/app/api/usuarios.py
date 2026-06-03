from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.core.security import get_current_coordinador, hash_password
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCreate, UsuarioUpdate, UsuarioResponse
from app.services.reporte_service import generar_excel_reporte, generar_pdf_reporte
from app.services.kpi_service import obtener_dashboard, MESES_ES
from app.services.email_service import enviar_reporte_mensual

# ─── USUARIOS ────────────────────────────────────────────────────────────────
usuarios_router = APIRouter(prefix="/usuarios", tags=["Usuarios"])

@usuarios_router.get("/", response_model=List[UsuarioResponse])
async def listar_usuarios(
    db: Session = Depends(get_db),
    _=Depends(get_current_coordinador)
):
    return db.query(Usuario).filter(Usuario.activo == True).order_by(Usuario.nombre).all()

@usuarios_router.post("/", response_model=UsuarioResponse, status_code=201)
async def crear_usuario(
    data: UsuarioCreate,
    db: Session = Depends(get_db),
    _=Depends(get_current_coordinador)
):
    if db.query(Usuario).filter(Usuario.email == data.email).first():
        raise HTTPException(400, "Email ya registrado")
    user = Usuario(**data.model_dump(exclude={"password"}),
                   password=hash_password(data.password))
    db.add(user); db.commit(); db.refresh(user)
    return user

@usuarios_router.put("/{user_id}", response_model=UsuarioResponse)
async def actualizar_usuario(
    user_id: int, data: UsuarioUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_current_coordinador)
):
    user = db.query(Usuario).filter(Usuario.id == user_id).first()
    if not user:
        raise HTTPException(404, "Usuario no encontrado")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(user, k, v)
    db.commit(); db.refresh(user)
    return user

# ─── REPORTES ────────────────────────────────────────────────────────────────
reportes_router = APIRouter(prefix="/reportes", tags=["Reportes"])

@reportes_router.get("/descargar/excel")
async def descargar_excel(
    mes: int = Query(..., ge=1, le=12),
    anio: int = Query(default=None),
    db: Session = Depends(get_db),
    _=Depends(get_current_coordinador)
):
    anio = anio or datetime.now().year
    path = generar_excel_reporte(db, mes, anio)
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=f"PUCE_TI_KPI_{anio}_{mes:02d}.xlsx"
    )

@reportes_router.get("/descargar/pdf")
async def descargar_pdf(
    mes: int = Query(..., ge=1, le=12),
    anio: int = Query(default=None),
    db: Session = Depends(get_db),
    _=Depends(get_current_coordinador)
):
    anio = anio or datetime.now().year
    path = generar_pdf_reporte(db, mes, anio)
    return FileResponse(path, media_type="application/pdf",
                        filename=f"PUCE_TI_KPI_{anio}_{mes:02d}.pdf")

@reportes_router.post("/enviar")
async def enviar_reporte(
    mes: int = Query(..., ge=1, le=12),
    anio: int = Query(default=None),
    db: Session = Depends(get_db),
    _=Depends(get_current_coordinador)
):
    anio = anio or datetime.now().year
    dashboard = obtener_dashboard(db, anio=anio)
    datos = {
        "por_tecnico": [t.model_dump() for t in dashboard.por_tecnico],
        "total_completadas": dashboard.completadas,
        "total_en_proceso":  dashboard.en_proceso,
        "total_pendientes":  dashboard.pendientes,
        "total_problemas":   dashboard.problemas,
        "pct_global":        dashboard.pct_cumplimiento,
    }
    xlsx_path = generar_excel_reporte(db, mes, anio)
    pdf_path  = generar_pdf_reporte(db, mes, anio)
    ok = await enviar_reporte_mensual(mes, anio, datos, pdf_path, xlsx_path)
    return {"enviado": ok, "mes": MESES_ES[mes], "anio": anio}
