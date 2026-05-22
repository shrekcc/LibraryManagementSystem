from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from jose import JWTError, jwt
from fastapi.security import OAuth2PasswordBearer
from schemas.borrow_record import BorrowRecordCreate, BorrowRecordResponse, BorrowRecordUpdate
from services.borrow_record import (
    create_borrow_record, return_book, get_user_borrow_records,
    get_overdue_records, calculate_fine
)
from services.book import get_book
from services.operation_log import create_operation_log
from services.user import get_user_by_username
from core.config import settings
from db.base import get_db
from db.models.user import User
from db.models.borrow_record import BorrowRecord, BorrowStatus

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

    records = get_user_borrow_records(db, user.id)
    return records

@borrow_router.get("/user/{user_id}", response_model=List[BorrowRecordResponse])
async def get_user_borrow_records_endpoint(
    user_id: int,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # 验证 token 并获取当前用户
    try:
        username = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])["sub"]
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    current_user = get_user_by_username(db, username)
    if not current_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # 检查权限
    if current_user.id != user_id and current_user.role not in ["admin", "staff"]:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )

    records = get_user_borrow_records(db, user_id)
    return records

@borrow_router.post("/{record_id}/return", response_model=BorrowRecordResponse)
async def return_book_endpoint(
    record_id: int,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # 验证 token 并获取当前用户
    try:
        username = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])["sub"]
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    current_user = get_user_by_username(db, username)
    if not current_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    record = db.query(BorrowRecord).filter(BorrowRecord.id == record_id).first()
    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Borrow record not found"
        )

    # 检查权限
    if record.user_id != current_user.id and current_user.role not in ["admin", "staff"]:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )

    returned_record = return_book(db, record_id)

    # Calculate fine if overdue
    if returned_record.return_date and returned_record.due_date < returned_record.return_date:
        fine = calculate_fine(db, record_id)
        returned_record.fine_amount = fine

    db.commit()
    db.refresh(returned_record)

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="RETURN",
        operation_data=f"Book returned: Record ID {record_id}, Fine: {returned_record.fine_amount}"
    )

    return returned_record

@borrow_router.get("/overdue", response_model=List[BorrowRecordResponse])
async def get_overdue_records_endpoint(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # 验证 token 并获取当前用户
    try:
        username = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])["sub"]
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    current_user = get_user_by_username(db, username)
    if not current_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if current_user.role not in ["admin", "staff"]:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )

    records = get_overdue_records(db)
    return records

@borrow_router.get("/statistics", response_model=dict)
async def get_borrow_statistics(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # 验证 token 并获取当前用户
    try:
        username = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])["sub"]
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    current_user = get_user_by_username(db, username)
    if not current_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    from services.stats import get_borrow_stats
    stats = get_borrow_stats(db)
    return stats

@borrow_router.post("/", response_model=BorrowRecordResponse)
async def create_borrow_record_endpoint(
    borrow: BorrowRecordCreate,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # 验证 token 并获取当前用户
    try:
        username = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])["sub"]
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    current_user = get_user_by_username(db, username)
    if not current_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    book = get_book(db, borrow.book_id)
    if book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    if book.available_copies <= 0:
        raise HTTPException(
            status_code=400,
            detail="Book not available for borrowing"
        )

    # Check if user already has an active borrow for this book
    user_records = get_user_borrow_records(db, current_user.id)
    for record in user_records:
        if record.book_id == borrow.book_id and record.status == BorrowStatus.ACTIVE:
            raise HTTPException(
                status_code=400,
                detail="You already have this book on loan"
            )

    db_record = create_borrow_record(
        db=db,
        user_id=current_user.id,
        book_id=borrow.book_id,
        days=30  # Default 30 days
    )

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="BORROW",
        operation_data=f"Borrow record created: Book ID {borrow.book_id}"
    )

    return db_record