from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import date, datetime
from app.models.kpi import EstadoEnum

class KPICreate(BaseModel):
    fecha: date
    actividad: str
    descripcion: Optional[str] = None
    link_evidencia: Optional[str] = None
    estado: EstadoEnum = EstadoEnum.pendiente

class KPIUpdate(BaseModel):
    actividad: Optional[str] = None
    descripcion: Optional[str] = None
    link_evidencia: Optional[str] = None
    estado: Optional[EstadoEnum] = None
    observacion: Optional[str] = None   # Solo coordinador

class KPIResponse(BaseModel):
    id: int
    tecnico_id: int
    tecnico_nombre: Optional[str] = None
    fecha: date
    actividad: str
    descripcion: Optional[str]
    link_evidencia: Optional[str]
    estado: EstadoEnum
    observacion: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class KPIStats(BaseModel):
    tecnico_id: int
    tecnico_nombre: str
    completados: int
    en_proceso: int
    pendientes: int
    problemas: int
    total: int
    pct_cumplimiento: float

class KPIMensual(BaseModel):
    mes: int
    mes_nombre: str
    anio: int
    completados: int
    en_proceso: int
    pendientes: int
    problemas: int
    total: int
    pct_cumplimiento: float

class DashboardResponse(BaseModel):
    total_tareas: int
    completadas: int
    en_proceso: int
    pendientes: int
    problemas: int
    pct_cumplimiento: float
    por_tecnico: List[KPIStats]
    tendencia_mensual: List[dict]
