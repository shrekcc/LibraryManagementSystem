from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List
from pydantic import BaseModel
from schemas.user import UserCreate, UserResponse, UserUpdate
from services.user import get_user_by_username, get_user_by_email, create_user, authenticate_user, get_users, update_user, delete_user
from core.security import create_access_token, get_password_hash
from core.config import settings
from core.dependencies import get_current_user, get_admin_user
from db.base import get_db
from db.models.user import User
from services.operation_log import create_operation_log

user_router = APIRouter()

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

@user_router.post("/register", response_model=UserResponse)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Username already registered"
        )
    db_user = get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    db_user = create_user(db=db, user=user)

    create_operation_log(
        db=db,
        user_id=db_user.id,
        operation_type="CREATE",
        operation_data=f"New user registered: {user.username}"
    )

    return db_user

@user_router.post("/login", response_model=Token)
async def login(username: str, password: str, db: Session = Depends(get_db)):
    user = authenticate_user(db, username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )

    create_operation_log(
        db=db,
        user_id=user.id,
        operation_type="LOGIN",
        operation_data=f"User logged in: {user.username}"
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }

@user_router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user

@user_router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user_update.password:
        user_update.hashed_password = get_password_hash(user_update.password)
        del user_update.password

    updated_user = update_user(db, current_user.id, user_update.dict(exclude_unset=True))
    if not updated_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="UPDATE",
        operation_data=f"User profile updated: {current_user.username}"
    )

    return updated_user

@user_router.get("/", response_model=List[UserResponse])
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    users = get_users(db, skip=skip, limit=limit)
    return users

@user_router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    user = get_user_by_username(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return user

@user_router.put("/{user_id}", response_model=UserResponse)
async def update_user_admin(
    user_id: int,
    user_update: UserUpdate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    if user_update.password:
        user_update.hashed_password = get_password_hash(user_update.password)
        del user_update.password

    updated_user = update_user(db, user_id, user_update.dict(exclude_unset=True))
    if not updated_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="UPDATE",
        operation_data=f"User updated by admin: {updated_user.username}"
    )

    return updated_user

@user_router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete own account"
        )

    from services.user import delete_user as delete_user_service
    delete_user_service(db, user_id)

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="DELETE",
        operation_data=f"User deleted by admin: {user.username}"
    )

    return {"message": "User deleted successfully"}