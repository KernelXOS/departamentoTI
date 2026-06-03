from sqlalchemy.orm import Session
from sqlalchemy import func, extract, case
from typing import List, Optional
from datetime import date
from app.models.kpi import KPI, EstadoEnum
from app.models.usuario import Usuario
from app.schemas.kpi import KPICreate, KPIUpdate, KPIStats, DashboardResponse

MESES_ES = {
    1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",
    7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"
}

def crear_kpi(db: Session, tecnico_id: int, data: KPICreate) -> KPI:
    kpi = KPI(tecnico_id=tecnico_id, **data.model_dump())
    db.add(kpi)
    db.commit()
    db.refresh(kpi)
    return kpi

def actualizar_kpi(db: Session, kpi_id: int, data: KPIUpdate, user_id: int, es_coordinador: bool) -> KPI:
    kpi = db.query(KPI).filter(KPI.id == kpi_id).first()
    if not kpi:
        return None
    # Solo el técnico dueño o coordinador puede editar
    if not es_coordinador and kpi.tecnico_id != user_id:
        return None
    update_data = data.model_dump(exclude_unset=True)
    # Solo coordinador puede poner observacion
    if not es_coordinador and "observacion" in update_data:
        del update_data["observacion"]
    for k, v in update_data.items():
        setattr(kpi, k, v)
    db.commit()
    db.refresh(kpi)
    return kpi

def obtener_kpis_tecnico(
    db: Session, tecnico_id: int,
    mes: Optional[int] = None, anio: Optional[int] = None
) -> List[KPI]:
    q = db.query(KPI).filter(KPI.tecnico_id == tecnico_id)
    if mes:
        q = q.filter(extract("month", KPI.fecha) == mes)
    if anio:
        q = q.filter(extract("year", KPI.fecha) == anio)
    return q.order_by(KPI.fecha.desc()).all()

def calcular_stats_tecnico(db: Session, tecnico_id: int, mes: int = None, anio: int = None) -> dict:
    q = db.query(KPI).filter(KPI.tecnico_id == tecnico_id)
    if mes:
        q = q.filter(extract("month", KPI.fecha) == mes)
    if anio:
        q = q.filter(extract("year", KPI.fecha) == anio)
    total        = q.count()
    completados  = q.filter(KPI.estado == EstadoEnum.completado).count()
    en_proceso   = q.filter(KPI.estado == EstadoEnum.en_proceso).count()
    pendientes   = q.filter(KPI.estado == EstadoEnum.pendiente).count()
    problemas    = q.filter(KPI.estado == EstadoEnum.problema_tecnico).count()
    pct          = round((completados / total * 100), 1) if total > 0 else 0.0
    return dict(total=total, completados=completados, en_proceso=en_proceso,
                pendientes=pendientes, problemas=problemas, pct_cumplimiento=pct)

def obtener_dashboard(db: Session, anio: int = None) -> DashboardResponse:
    from datetime import datetime
    anio = anio or datetime.now().year
    tecnicos = db.query(Usuario).filter(
        Usuario.activo == True,
        Usuario.rol == "tecnico"
    ).all()

    por_tecnico = []
    totales = dict(completadas=0, en_proceso=0, pendientes=0, problemas=0, total=0)

    for t in tecnicos:
        stats = calcular_stats_tecnico(db, t.id, anio=anio)
        por_tecnico.append(KPIStats(
            tecnico_id=t.id,
            tecnico_nombre=t.nombre_completo,
            **stats
        ))
        totales["completadas"]  += stats["completados"]
        totales["en_proceso"]   += stats["en_proceso"]
        totales["pendientes"]   += stats["pendientes"]
        totales["problemas"]    += stats["problemas"]
        totales["total"]        += stats["total"]

    pct_global = round(totales["completadas"] / totales["total"] * 100, 1) if totales["total"] > 0 else 0.0

    # Tendencia mensual (todos los técnicos)
    tendencia = []
    for mes in range(1, 13):
        total_mes = db.query(KPI).filter(
            extract("year", KPI.fecha) == anio,
            extract("month", KPI.fecha) == mes
        ).count()
        comp_mes = db.query(KPI).filter(
            extract("year", KPI.fecha) == anio,
            extract("month", KPI.fecha) == mes,
            KPI.estado == EstadoEnum.completado
        ).count()
        if total_mes > 0:
            tendencia.append({
                "mes": mes,
                "mes_nombre": MESES_ES[mes],
                "total": total_mes,
                "completados": comp_mes,
                "pct": round(comp_mes / total_mes * 100, 1)
            })

    return DashboardResponse(
        total_tareas=totales["total"],
        completadas=totales["completadas"],
        en_proceso=totales["en_proceso"],
        pendientes=totales["pendientes"],
        problemas=totales["problemas"],
        pct_cumplimiento=pct_global,
        por_tecnico=por_tecnico,
        tendencia_mensual=tendencia
    )
