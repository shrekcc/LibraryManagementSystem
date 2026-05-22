from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from schemas.book import BookCreate, BookUpdate, BookResponse
from services.book import (
    get_books, get_book, create_book, update_book, delete_book,
    get_book_by_isbn, get_available_books
)
from services.category import get_category
from services.operation_log import create_operation_log
from core.dependencies import get_current_user
from db.base import get_db
from db.models.user import User
from db.models.book import BookStatus

book_router = APIRouter()

@book_router.post("/", response_model=BookResponse)
async def create_book_endpoint(
    book: BookCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if category exists
    if book.category_id:
        category = get_category(db, book.category_id)
        if not category:
            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

    # Check if ISBN already exists
    existing_book = get_book_by_isbn(db, book.isbn)
    if existing_book:
        raise HTTPException(
            status_code=400,
            detail="ISBN already exists"
        )

    db_book = create_book(db=db, book=book)

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="CREATE",
        operation_data=f"Book created: {book.title} (ISBN: {book.isbn})"
    )

    return db_book

@book_router.get("/", response_model=List[BookResponse])
async def get_books_endpoint(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = Query(None, description="Search in title, author, ISBN, publisher"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    books = get_books(db, skip=skip, limit=limit, search=search)
    return books

@book_router.get("/available", response_model=List[BookResponse])
async def get_available_books_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    books = get_available_books(db)
    return books

@book_router.get("/{book_id}", response_model=BookResponse)
async def get_book_endpoint(
    book_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    book = get_book(db, book_id=book_id)
    if book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )
    return book

@book_router.put("/{book_id}", response_model=BookResponse)
async def update_book_endpoint(
    book_id: int,
    book_update: BookUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    book = get_book(db, book_id=book_id)
    if book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    # Check if category exists
    if book_update.category_id:
        category = get_category(db, book_update.category_id)
        if not category:
            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

    # Check if ISBN is being changed and already exists
    if book_update.isbn and book_update.isbn != book.isbn:
        existing_book = get_book_by_isbn(db, book_update.isbn)
        if existing_book:
            raise HTTPException(
                status_code=400,
                detail="ISBN already exists"
            )

    # Validate available copies
    if (book_update.total_copies is not None and book_update.available_copies is not None and
        book_update.available_copies > book_update.total_copies):
        raise HTTPException(
            status_code=400,
            detail="Available copies cannot exceed total copies"
        )

    updated_book = update_book(db, book_id, book_update.dict(exclude_unset=True))
    if not updated_book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="UPDATE",
        operation_data=f"Book updated: {updated_book.title} (ID: {book_id})"
    )

    return updated_book

@book_router.delete("/{book_id}")
async def delete_book_endpoint(
    book_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    book = get_book(db, book_id=book_id)
    if book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    # Check if user has permission (admin or staff)
    if current_user.role not in ["admin", "staff"]:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )

    # Check if book has active borrow records
    from services.borrow_record import get_user_borrow_records
    borrow_records = get_user_borrow_records(db, book_id)
    if any(record.status == "active" for record in borrow_records):
        raise HTTPException(
            status_code=400,
            detail="Cannot delete book with active borrow records"
        )

    delete_book(db, book_id)

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="DELETE",
        operation_data=f"Book deleted: {book.title} (ID: {book_id})"
    )

    return {"message": "Book deleted successfully"}

@book_router.post("/{book_id}/borrow")
async def borrow_book(
    book_id: int,
    days: int = Query(30, ge=1, le=365, description="Number of days to borrow"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    book = get_book(db, book_id=book_id)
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

    from services.borrow_record import create_borrow_record
    from services.operation_log import create_operation_log

    borrow_record = create_borrow_record(
        db=db,
        user_id=current_user.id,
        book_id=book_id,
        days=days
    )

    create_operation_log(
        db=db,
        user_id=current_user.id,
        operation_type="BORROW",
        operation_data=f"Book borrowed: {book.title} (ID: {book_id}) for {days} days"
    )

    return {"message": "Book borrowed successfully", "borrow_id": borrow_record.id}