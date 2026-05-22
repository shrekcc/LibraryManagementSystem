from sqlalchemy.orm import Session
from sqlalchemy import or_
from db.models.book import Book, BookStatus
from schemas.book import BookCreate, BookUpdate

def get_books(db: Session, skip: int = 0, limit: int = 100, search: str = None):
    query = db.query(Book)
    if search:
        query = query.filter(
            or_(
                Book.title.contains(search),
                Book.author.contains(search),
                Book.isbn.contains(search),
                Book.publisher.contains(search)
            )
        )
    return query.offset(skip).limit(limit).all()

def get_book(db: Session, book_id: int):
    return db.query(Book).filter(Book.id == book_id).first()

def get_book_by_isbn(db: Session, isbn: str):
    return db.query(Book).filter(Book.isbn == isbn).first()

def create_book(db: Session, book: BookCreate):
    db_book = Book(**book.dict())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def update_book(db: Session, book_id: int, book_update: dict):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if db_book:
        for key, value in book_update.items():
            setattr(db_book, key, value)
        db.commit()
        db.refresh(db_book)
    return db_book

def delete_book(db: Session, book_id: int):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if db_book:
        db.delete(db_book)
        db.commit()
    return db_book

def get_available_books(db: Session):
    return db.query(Book).filter(Book.available_copies > 0).all()

def update_book_copies(db: Session, book_id: int, total_copies: int, available_copies: int):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if db_book:
        db_book.total_copies = total_copies
        db_book.available_copies = available_copies
        db.commit()
        db.refresh(db_book)
    return db_book