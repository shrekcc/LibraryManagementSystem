from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from db.models.borrow_record import BorrowStatus

class BorrowRecordBase(BaseModel):
    book_id: int
    due_date: datetime

class BorrowRecordCreate(BorrowRecordBase):
    pass

class BorrowRecordUpdate(BaseModel):
    return_date: Optional[datetime] = None
    status: Optional[BorrowStatus] = None
    fine_amount: Optional[int] = None
    notes: Optional[str] = None

class BorrowRecordResponse(BorrowRecordBase):
    id: int
    user_id: int
    borrow_date: datetime
    return_date: Optional[datetime] = None
    status: BorrowStatus
    fine_amount: int
    notes: Optional[str] = None

    class Config:
        from_attributes = True