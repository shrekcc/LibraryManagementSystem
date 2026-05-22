from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class BookStats(BaseModel):
    total_books: int
    available_books: int
    borrowed_books: int
    overdue_books: int

class BorrowStats(BaseModel):
    total_borrows: int
    active_borrows: int
    overdue_borrows: int
    total_fines: int

class UserStats(BaseModel):
    total_users: int
    active_users: int
    new_users_this_month: int

class CategoryStats(BaseModel):
    name: str
    book_count: int
    borrowed_count: int

class DashboardStats(BaseModel):
    books: BookStats
    borrows: BorrowStats
    users: UserStats
    popular_categories: List[CategoryStats]