from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_api_key
from app.schemas.user import TokenOut, UserCreate, UserLogin, UserOut
from app.services import user_service

router = APIRouter(prefix="/auth")


@router.post("/register", response_model=UserOut, status_code=201)
async def register(body: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await user_service.get_user_by_username(db, body.username)
    if existing:
        raise HTTPException(status_code=409, detail="Username already exists")
    return await user_service.create_user(
        db, username=body.username, email=body.email, password=body.password,
        role=body.role, organization=body.organization,
    )


@router.post("/login", response_model=TokenOut)
async def login(body: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await user_service.authenticate(db, body.username, body.password)
    if result is None:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    user, token = result
    return {"access_token": token, "token_type": "bearer", "role": user.role, "username": user.username}


@router.get("/users", response_model=list[UserOut], dependencies=[Depends(verify_api_key)])
async def list_users(db: AsyncSession = Depends(get_db)):
    return await user_service.list_users(db)


@router.get("/me", response_model=UserOut, dependencies=[Depends(verify_api_key)])
async def get_me(db: AsyncSession = Depends(get_db)):
    users = await user_service.list_users(db)
    if not users:
        raise HTTPException(status_code=404, detail="No users found")
    return users[0]
