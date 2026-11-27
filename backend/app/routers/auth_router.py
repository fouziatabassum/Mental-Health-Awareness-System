from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UserOut)
def register(payload: schemas.UserRegister, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    org_id = None
    if payload.role == models.UserRole.admin:
        if not payload.organization_name:
            raise HTTPException(
                status_code=400, detail="organization_name is required for admin registration"
            )
        org = db.query(models.Organization).filter(
            models.Organization.name == payload.organization_name
        ).first()
        if org:
            raise HTTPException(status_code=400, detail="Organization already exists")
        org = models.Organization(name=payload.organization_name)
        db.add(org)
        db.commit()
        db.refresh(org)
        org_id = org.id
    else:
        if payload.organization_id:
            org = db.query(models.Organization).filter(
                models.Organization.id == payload.organization_id
            ).first()
            if not org:
                raise HTTPException(status_code=400, detail="Invalid organization_id")
            org_id = org.id

    user = models.User(
        name=payload.name,
        email=payload.email,
        hashed_password=auth.hash_password(payload.password),
        role=payload.role,
        organization_id=org_id,
        department=payload.department,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # OAuth2PasswordRequestForm uses "username" as the field name; we treat it as email.
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = auth.create_access_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user
