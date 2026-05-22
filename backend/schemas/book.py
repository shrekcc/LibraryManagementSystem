from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from db.models.book import BookStatus

class BookBase(BaseModel):
    isbn: str
    title: str
    author: str
    publisher: Optional[str] = None
    publish_year: Optional[int] = None
    category_id: Optional[int] = None
    total_copies: int = 1
    available_copies: int = 1
    location: Optional[str] = None
    description: Optional[str] = None
    status: BookStatus = BookStatus.AVAILABLE
    cover_image: Optional[str] = None

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    isbn: Optional[str] = None
    title: Optional[str] = None
    author: Optional[str] = None
    publisher: Optional[str] = None
    publish_year: Optional[int] = None
    category_id: Optional[int] = None
    total_copies: Optional[int] = None
    available_copies: Optional[int] = None
    location: Optional[str] = None
    description: Optional[str] = None
    status: Optional[BookStatus] = None
    cover_image: Optional[str] = None

class BookResponse(BookBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True