from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import date
from app.core.database import get_db
from app.core.security import get_current_user, get_current_coordinador
from app.schemas.kpi import KPICreate, KPIUpdate, KPIResponse, DashboardResponse
from app.services import kpi_service
from app.models.kpi import ACTIVIDADES_POR_TECNICO
from app.models.usuario import Usuario

router = APIRouter(prefix="/kpis", tags=["KPIs"])

@router.get("/dashboard", response_model=DashboardResponse)
async def dashboard(
    anio: int = Query(default=None),
    current_user=Depends(get_current_coordinador),
    db: Session = Depends(get_db)
):
    return kpi_service.obtener_dashboard(db, anio=anio)

@router.get("/mis-actividades")
async def mis_actividades(current_user=Depends(get_current_user)):
    acts = ACTIVIDADES_POR_TECNICO.get(current_user.nombre, [])
    return {"actividades": acts}

@router.post("/", response_model=KPIResponse, status_code=201)
async def crear_kpi(
    data: KPICreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    kpi = kpi_service.crear_kpi(db, current_user.id, data)
    return _to_response(kpi, current_user.nombre_completo)

@router.get("/", response_model=List[KPIResponse])
async def listar_kpis(
    mes: Optional[int]  = Query(None, ge=1, le=12),
    anio: Optional[int] = Query(None),
    tecnico_id: Optional[int] = Query(None),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Técnicos solo ven los suyos; coordinadores ven todos
    if current_user.rol == "tecnico":
        tecnico_id = current_user.id
    elif tecnico_id is None:
        # Coordinador sin filtro: todos
        from app.models.kpi import KPI
        from sqlalchemy import extract
        q = db.query(KPI)
        if mes:  q = q.filter(extract("month", KPI.fecha) == mes)
        if anio: q = q.filter(extract("year",  KPI.fecha) == anio)
        kpis = q.order_by(KPI.fecha.desc()).all()
        return [_to_response(k, k.tecnico.nombre_completo) for k in kpis]

    kpis = kpi_service.obtener_kpis_tecnico(db, tecnico_id, mes, anio)
    user = db.query(Usuario).filter(Usuario.id == tecnico_id).first()
    nombre = user.nombre_completo if user else ""
    return [_to_response(k, nombre) for k in kpis]

@router.get("/{kpi_id}", response_model=KPIResponse)
async def obtener_kpi(kpi_id: int, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    from app.models.kpi import KPI
    kpi = db.query(KPI).filter(KPI.id == kpi_id).first()
    if not kpi:
        raise HTTPException(404, "KPI no encontrado")
    if current_user.rol == "tecnico" and kpi.tecnico_id != current_user.id:
        raise HTTPException(403, "Sin acceso")
    return _to_response(kpi, kpi.tecnico.nombre_completo)

@router.put("/{kpi_id}", response_model=KPIResponse)
async def actualizar_kpi(
    kpi_id: int, data: KPIUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    es_coord = current_user.rol in ("coordinador", "admin")
    kpi = kpi_service.actualizar_kpi(db, kpi_id, data, current_user.id, es_coord)
    if not kpi:
        raise HTTPException(404, "KPI no encontrado o sin permiso")
    return _to_response(kpi, kpi.tecnico.nombre_completo)

@router.delete("/{kpi_id}", status_code=204)
async def eliminar_kpi(kpi_id: int, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    from app.models.kpi import KPI
    kpi = db.query(KPI).filter(KPI.id == kpi_id).first()
    if not kpi:
        raise HTTPException(404, "KPI no encontrado")
    if current_user.rol == "tecnico" and kpi.tecnico_id != current_user.id:
        raise HTTPException(403, "Sin acceso")
    db.delete(kpi); db.commit()

@router.get("/stats/tecnico/{tecnico_id}")
async def stats_tecnico(
    tecnico_id: int,
    mes: Optional[int] = None,
    anio: Optional[int] = None,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.rol == "tecnico" and current_user.id != tecnico_id:
        raise HTTPException(403, "Sin acceso")
    return kpi_service.calcular_stats_tecnico(db, tecnico_id, mes, anio)

def _to_response(kpi, nombre: str) -> KPIResponse:
    return KPIResponse(
        id=kpi.id, tecnico_id=kpi.tecnico_id, tecnico_nombre=nombre,
        fecha=kpi.fecha, actividad=kpi.actividad, descripcion=kpi.descripcion,
        link_evidencia=kpi.link_evidencia, estado=kpi.estado,
        observacion=kpi.observacion, created_at=kpi.created_at
    )
