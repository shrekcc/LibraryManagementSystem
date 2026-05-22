from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from schemas.stats import DashboardStats, BookStats, BorrowStats, UserStats
from services.stats import get_dashboard_stats, get_book_stats, get_borrow_stats, get_user_stats
from core.dependencies import get_current_user
from db.base import get_db
from db.models.user import User

stats_router = APIRouter()

@stats_router.get("/test-simple")
async def test_simple():
    return {"message": "Simple endpoint works"}

@stats_router.get("/test")
async def test_endpoint():
    return {"message": "Stats router works!"}

@stats_router.get("/dashboard")
async def get_dashboard_stats_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        if current_user.role not in ["admin", "staff"]:
            raise HTTPException(
                status_code=403,
                detail="Not enough permissions"
            )

        # 直接查询数据库，避免复杂的对象序列化
        from db.models import Book, BorrowRecord, User, Category
        from sqlalchemy import func, desc

        books_stats = {
            "total_books": db.query(Book).count(),
            "available_books": db.query(Book).filter(Book.available_copies > 0).count(),
            "borrowed_books": db.query(Book).filter(Book.available_copies == 0).count(),
            "overdue_books": db.query(BorrowRecord).filter(
                BorrowRecord.status == "active",
                BorrowRecord.due_date < func.now()
            ).count()
        }

        return {
            "books": books_stats,
            "borrows": {
                "total_borrows": db.query(BorrowRecord).count(),
                "active_borrows": db.query(BorrowRecord).filter(BorrowRecord.status == "active").count(),
                "overdue_borrows": db.query(BorrowRecord).filter(
                    BorrowRecord.status == "active",
                    BorrowRecord.due_date < func.now()
                ).count(),
                "total_fines": 0
            },
            "users": {
                "total_users": db.query(User).count(),
                "active_users": db.query(User).filter(User.is_active == True).count(),
                "new_users_this_month": 0  # 简化处理
            },
            "popular_categories": []
        }

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"Dashboard stats error: {str(e)}"
        raise HTTPException(
            status_code=500,
            detail=error_detail
        )
    import logging

    # 设置日志
    logging.basicConfig(level=logging.DEBUG)
    logger = logging.getLogger(__name__)

    try:
        logger.debug(f"User: {current_user.username}, Role: {current_user.role}")

        if current_user.role not in ["admin", "staff"]:
            logger.warning(f"Unauthorized access attempt by {current_user.username}")
            raise HTTPException(
                status_code=403,
                detail="Not enough permissions"
            )

        # 先返回一个简单的测试响应
        return {"message": "Test dashboard endpoint works!"}

    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        import traceback
        error_detail = f"Dashboard stats error: {str(e)}\n{traceback.format_exc()}"
        logger.error(f"Dashboard stats error: {error_detail}")
        raise HTTPException(
            status_code=500,
            detail=error_detail
        )

@stats_router.get("/books", response_model=BookStats)
async def get_book_stats_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "staff"]:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    return get_book_stats(db)

@stats_router.get("/borrows", response_model=BorrowStats)
async def get_borrow_stats_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "staff"]:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    return get_borrow_stats(db)

@stats_router.get("/users", response_model=UserStats)
async def get_user_stats_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role not in ["admin", "staff"]:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    return get_user_stats(db)