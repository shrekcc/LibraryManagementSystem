from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_
from db.models.borrow_record import BorrowRecord, BorrowStatus
from db.models.book import BookStatus
from services.book import get_book
from services.user import get_user_by_username

def create_borrow_record(db: Session, user_id: int, book_id: int, days: int = 30):
    due_date = datetime.utcnow() + timedelta(days=days)
    db_record = BorrowRecord(
        user_id=user_id,
        book_id=book_id,
        due_date=due_date
    )
    db.add(db_record)

    # Update book status
    book = get_book(db, book_id)
    if book:
        book.available_copies -= 1
        if book.available_copies == 0:
            book.status = BookStatus.BORROWED

    db.commit()
    db.refresh(db_record)
    return db_record

def return_book(db: Session, record_id: int):
    db_record = db.query(BorrowRecord).filter(BorrowRecord.id == record_id).first()
    if db_record:
        db_record.return_date = datetime.utcnow()
        db_record.status = BorrowStatus.RETURNED

        # Update book status
        book = get_book(db, db_record.book_id)
        if book:
            book.available_copies += 1
            if book.available_copies > 0:
                book.status = BookStatus.AVAILABLE

        db.commit()
        db.refresh(db_record)
    return db_record

def get_user_borrow_records(db: Session, user_id: int):
    return db.query(BorrowRecord).filter(BorrowRecord.user_id == user_id).all()

def get_overdue_records(db: Session):
    return db.query(BorrowRecord).filter(
        and_(
            BorrowRecord.status == BorrowStatus.ACTIVE,
            BorrowRecord.due_date < datetime.utcnow()
        )
    ).all()

def calculate_fine(db: Session, record_id: int):
    db_record = db.query(BorrowRecord).filter(BorrowRecord.id == record_id).first()
    if db_record and db_record.return_date:
        overdue_days = (db_record.return_date - db_record.due_date).days
        if overdue_days > 0:
            return overdue_days * 1  # 1 yuan per day
    return 0