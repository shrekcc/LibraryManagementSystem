from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from jose import JWTError, jwt
from fastapi.security import OAuth2PasswordBearer
from schemas.borrow_record import BorrowRecordResponse
from services.borrow_record import get_user_borrow_records
from services.user import get_user_by_username
from core.config import settings
from db.base import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/user/login")
borrow_router = APIRouter()

@borrow_router.get("/my", response_model=List[BorrowRecordResponse])
async def get_my_borrow_records(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # 从 token 中获取用户名
    try:
        username = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])["sub"]
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    # 从数据库获取用户
    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # 获取用户的借阅记录
    records = get_user_borrow_records(db, user.id)
    return records


@borrow_router.put("/{borrow_id}/return")
async def return_book(
    borrow_id: int,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """归还图书"""
    # 从 token 中获取用户名
    try:
        username = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])["sub"]
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    # 从数据库获取用户
    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # 导入模型
    from db.models.borrow_record import BorrowRecord
    from db.models.book import Book

    # 获取借阅记录
    borrow_record = db.query(BorrowRecord).filter(
        BorrowRecord.id == borrow_id,
        BorrowRecord.user_id == user.id
    ).first()

    if not borrow_record:
        raise HTTPException(
            status_code=404,
            detail="借阅记录不存在"
        )

    # 检查是否已归还
    if borrow_record.return_date:
        raise HTTPException(
            status_code=400,
            detail="图书已经归还"
        )

    # 更新归还日期
    from datetime import datetime
    borrow_record.return_date = datetime.utcnow()
    borrow_record.status = "returned"

    # 更新图书库存
    book = db.query(Book).filter(Book.id == borrow_record.book_id).first()
    if book:
        book.available_copies += 1

    # 提交事务
    db.commit()

    return {"message": "归还成功"}