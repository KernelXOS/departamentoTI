#!/usr/bin/env python3
"""
Script para crear los usuarios iniciales del sistema.
Ejecutar UNA VEZ después de crear la base de datos:
    cd backend && python scripts/seed.py
"""
import sys; sys.path.insert(0, ".")
from app.core.database import SessionLocal, Base, engine
from app.core.security import hash_password
from app.models.usuario import Usuario, RolEnum

Base.metadata.create_all(bind=engine)

USUARIOS_INICIALES = [
    # Coordinador (TÚ)
    dict(nombre="Tu Nombre",   apellido="Tu Apellido",
         email="coordinador@puce.edu.ec", cargo="Coordinador de TI",
         password="Admin2026!", rol=RolEnum.admin),
    # Técnicos
    dict(nombre="Salvador",  apellido="Apellido", email="salvador@puce.edu.ec",
         cargo="Técnico Senior TI", password="Puce2026!", rol=RolEnum.tecnico),
    dict(nombre="Brayan",    apellido="Apellido", email="brayan@puce.edu.ec",
         cargo="Técnico Microsoft & Seguridad", password="Puce2026!", rol=RolEnum.tecnico),
    dict(nombre="Cristian",  apellido="Apellido", email="cristian@puce.edu.ec",
         cargo="Técnico Redes", password="Puce2026!", rol=RolEnum.tecnico),
    dict(nombre="Kleber",    apellido="Apellido", email="kleber@puce.edu.ec",
         cargo="Técnico Banner/SAP", password="Puce2026!", rol=RolEnum.tecnico),
    dict(nombre="Leandro",   apellido="Apellido", email="leandro@puce.edu.ec",
         cargo="Desarrollador TI", password="Puce2026!", rol=RolEnum.tecnico),
    dict(nombre="Gregorio",  apellido="Gualavisi", email="gregorio@puce.edu.ec",
         cargo="Asistente TI", password="Puce2026!", rol=RolEnum.tecnico),
    dict(nombre="Adrián",    apellido="Apellido", email="adrian@puce.edu.ec",
         cargo="Soporte Técnico", password="Puce2026!", rol=RolEnum.tecnico),
]

def seed():
    db = SessionLocal()
    creados = 0
    for u in USUARIOS_INICIALES:
        existe = db.query(Usuario).filter(Usuario.email == u["email"]).first()
        if not existe:
            user = Usuario(
                nombre=u["nombre"], apellido=u["apellido"], email=u["email"],
                cargo=u.get("cargo"), rol=u["rol"],
                password=hash_password(u["password"])
            )
            db.add(user); creados += 1
    db.commit(); db.close()
    print(f"✅ {creados} usuarios creados")
    print("⚠️  IMPORTANTE: Cambia las contraseñas en el sistema después del primer login!")

if __name__ == "__main__":
    seed()
