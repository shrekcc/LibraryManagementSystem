from .user import User
from .category import Category
from .book import Book, BookStatus
from .borrow_record import BorrowRecord, BorrowStatus
from .operation_log import OperationLog

def create_tables():
    from db.base import Base
    from sqlalchemy import create_engine
    from core.config import settings

    engine = create_engine(settings.DATABASE_URL)
    Base.metadata.create_all(bind=engine)