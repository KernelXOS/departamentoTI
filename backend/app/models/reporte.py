from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Reporte(Base):
    __tablename__ = "reportes"

    id           = Column(Integer, primary_key=True, index=True)
    tecnico_id   = Column(Integer, ForeignKey("usuarios.id"), nullable=True)  # NULL = reporte departamento
    mes          = Column(Integer, nullable=False)   # 1-12
    anio         = Column(Integer, nullable=False)
    completados  = Column(Integer, default=0)
    en_proceso   = Column(Integer, default=0)
    pendientes   = Column(Integer, default=0)
    problemas    = Column(Integer, default=0)
    total        = Column(Integer, default=0)
    pct_cumplimiento = Column(Float, default=0.0)
    detalle_json = Column(JSON)          # Datos completos para el reporte
    archivo_pdf  = Column(String(500))   # Ruta al PDF generado
    archivo_xlsx = Column(String(500))   # Ruta al Excel generado
    enviado_email = Column(String(1), default="N")
    created_at   = Column(DateTime(timezone=True), server_default=func.now())

    tecnico      = relationship("Usuario", back_populates="reportes")
