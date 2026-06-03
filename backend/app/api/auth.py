from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, create_access_token, get_current_user, hash_password
from app.models.usuario import Usuario
from app.schemas.usuario import LoginRequest, TokenResponse, UsuarioResponse, PasswordChange

router = APIRouter(prefix="/auth", tags=["Autenticación"])

@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(Usuario).filter(Usuario.email == data.email).first()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )
    if not user.activo:
        raise HTTPException(status_code=403, detail="Usuario desactivado")

    token = create_access_token({"sub": str(user.id), "rol": user.rol})
    return TokenResponse(access_token=token, user=UsuarioResponse.model_validate(user))

@router.get("/me", response_model=UsuarioResponse)
async def get_me(current_user=Depends(get_current_user)):
    return current_user

@router.post("/cambiar-password")
async def cambiar_password(
    data: PasswordChange,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not verify_password(data.password_actual, current_user.password):
        raise HTTPException(status_code=400, detail="Contraseña actual incorrecta")
    current_user.password = hash_password(data.password_nuevo)
    db.commit()
    return {"mensaje": "Contraseña actualizada correctamente"}
