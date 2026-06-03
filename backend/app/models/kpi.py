from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base

class EstadoEnum(str, enum.Enum):
    completado        = "Completado"
    en_proceso        = "En Proceso"
    pendiente         = "Pendiente"
    problema_tecnico  = "Problema Técnico"

class KPI(Base):
    __tablename__ = "kpis"

    id           = Column(Integer, primary_key=True, index=True)
    tecnico_id   = Column(Integer, ForeignKey("usuarios.id"), nullable=False, index=True)
    fecha        = Column(Date, nullable=False, index=True)
    actividad    = Column(String(255), nullable=False)
    descripcion  = Column(Text)
    link_evidencia = Column(String(500))
    estado       = Column(Enum(EstadoEnum), nullable=False, default=EstadoEnum.pendiente)
    observacion  = Column(Text)          # Solo coordinador puede llenar
    created_at   = Column(DateTime(timezone=True), server_default=func.now())
    updated_at   = Column(DateTime(timezone=True), onupdate=func.now())

    tecnico      = relationship("Usuario", back_populates="kpis")

ACTIVIDADES_POR_TECNICO = {
    "Salvador": [
        "Supervisión infraestructura y servidores",
        "Admin servicios locales y CEDIA",
        "Migración y balanceo de cargas",
        "Gestión de contenedores (Docker)",
        "Admin plataformas de aulas virtuales",
        "Soporte técnico N2/N3",
        "Gestión firewalls y túneles VPN",
        "Admin y optimización BD",
        "Supervisión redes y telecomunicaciones",
        "Monitoreo enlaces fibra/SSL/DNS",
    ],
    "Brayan": [
        "Monitoreo Políticas Seguridad",
        "Admin Centro Microsoft y Azure",
        "Gestión Active Directory",
        "Soporte Técnico Docentes",
        "Gestión de Cuentas Locales",
        "Admin servidor de impresoras",
        "Gestión accesos condicionales",
        "Habilitación Biométrico",
        "Admin Licencias Microsoft",
    ],
    "Cristian": [
        "Monitoreo APs y Conectividad",
        "Configuración Equipos de Red",
        "Gestión de Telefonía",
        "Gestión de Aruba",
        "Mantenimiento Firewall y Políticas",
        "Diseño y Cableado Estructurado",
        "Garantizar continuidad conectividad",
    ],
    "Kleber": [
        "Reuniones Plataforma Banner",
        "Gestión del catálogo de cursos",
        "Registro distributivo Banner",
        "Mantenimiento del CAPP",
        "Configuración correquisitos",
        "Componentes calificables",
        "Pruebas procesos Banner",
        "Solución novedades Banner",
        "Capacitaciones SAP/Banner",
        "Apertura periodos",
    ],
    "Leandro": [
        "Desarrollo apps web",
        "Análisis datos",
        "Consultas SQL",
        "Automatización de datos",
        "Soporte Docker",
        "Sitios WordPress",
        "Monitoreo recursos",
        "Repositorios Git",
        "Documentación técnica",
        "Seguridad de datos",
    ],
    "Gregorio": [
        "Apoyo general TI",
        "Programar informes",
        "Soporte redes",
        "Asistente redes / Aruba",
        "Software asistencia TI",
        "Asistencia otros departamentos",
        "Soporte técnico usuarios",
        "Documentación y reportes",
    ],
    "Adrián": [
        "Soporte técnico usuarios",
        "Manejo librerías Adobe y licencias",
        "Soporte técnico en sitios y oficina",
        "Administración antivirus y reglas",
        "Administración/Soporte SharePoint Nube",
        "Coordinación con estudiantes",
        "Gestión de informes",
        "Gestión de procesos internos - Soporte",
    ],
}
