from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base

class RolEnum(str, enum.Enum):
    tecnico     = "tecnico"
    coordinador = "coordinador"
    admin       = "admin"

class Usuario(Base):
    __tablename__ = "usuarios"

    id         = Column(Integer, primary_key=True, index=True)
    nombre     = Column(String(100), nullable=False)
    apellido   = Column(String(100), nullable=False)
    email      = Column(String(150), unique=True, index=True, nullable=False)
    cargo      = Column(String(150))
    password   = Column(String(255), nullable=False)
    rol        = Column(Enum(RolEnum), default=RolEnum.tecnico, nullable=False)
    activo     = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    kpis       = relationship("KPI", back_populates="tecnico", cascade="all, delete-orphan")
    reportes   = relationship("Reporte", back_populates="tecnico")

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"
