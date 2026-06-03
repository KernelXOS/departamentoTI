from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.models.usuario import RolEnum

class UsuarioCreate(BaseModel):
    nombre: str
    apellido: str
    email: EmailStr
    cargo: Optional[str] = None
    password: str
    rol: RolEnum = RolEnum.tecnico

class UsuarioUpdate(BaseModel):
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    cargo: Optional[str] = None
    activo: Optional[bool] = None

class UsuarioResponse(BaseModel):
    id: int
    nombre: str
    apellido: str
    email: str
    cargo: Optional[str]
    rol: RolEnum
    activo: bool
    created_at: datetime

    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UsuarioResponse

class PasswordChange(BaseModel):
    password_actual: str
    password_nuevo: str
