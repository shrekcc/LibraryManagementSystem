from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from schemas.borrow_record import BorrowRecordResponse
from services.borrow_record import get_user_borrow_records
from services.user import get_user_by_username
from core.config import settings
from db.base import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/user/login")
borrow_router = APIRouter()

@borrow_router.get("/my", response_model=list[BorrowRecordResponse])
async def get_my_borrow_records(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        # 从 token 中获取用户名
        username = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])["sub"]
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    # 从数据库获取用户
    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # 获取用户的借阅记录
    records = get_user_borrow_records(db, user.id)
    return records