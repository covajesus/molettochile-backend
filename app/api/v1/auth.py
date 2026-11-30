from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import auth_service, current_admin
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginBody(BaseModel):
    email: str
    password: str


class RegisterBody(BaseModel):
    name: str
    email: str
    password: str


@router.post("/login")
def login(body: LoginBody, service: AuthService = Depends(auth_service)):
    try:
        return service.login(body.email, body.password)
    except PermissionError:
        raise HTTPException(status_code=401, detail="correo o clave incorrectos") from None


@router.post("/register")
def register(body: RegisterBody, service: AuthService = Depends(auth_service)):
    try:
        return service.register_shopper(body.name, body.email, body.password)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from None


@router.get("/me")
def me(admin: dict = Depends(current_admin)):
    return {"email": admin["sub"], "role": admin["role"]}
