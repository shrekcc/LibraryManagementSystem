from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from db.models import Book, BorrowRecord, User, Category
from schemas.stats import BookStats, BorrowStats, UserStats, CategoryStats, DashboardStats

def get_book_stats(db: Session):
    total_books = db.query(Book).count()
    available_books = db.query(Book).filter(Book.available_copies > 0).count()
    borrowed_books = db.query(Book).filter(Book.available_copies == 0).count()
    overdue_books = db.query(BorrowRecord).filter(
        BorrowRecord.status == "active",
        BorrowRecord.due_date < func.now()
    ).count()

    return BookStats(
        total_books=total_books,
        available_books=available_books,
        borrowed_books=borrowed_books,
        overdue_books=overdue_books
    )

def get_borrow_stats(db: Session):
    total_borrows = db.query(BorrowRecord).count()
    active_borrows = db.query(BorrowRecord).filter(BorrowRecord.status == "active").count()
    overdue_borrows = db.query(BorrowRecord).filter(
        BorrowRecord.status == "active",
        BorrowRecord.due_date < func.now()
    ).count()
    total_fines = db.query(func.sum(BorrowRecord.fine_amount)).scalar() or 0

    return BorrowStats(
        total_borrows=total_borrows,
        active_borrows=active_borrows,
        overdue_borrows=overdue_borrows,
        total_fines=total_fines
    )

def get_user_stats(db: Session):
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    from datetime import datetime
    current_month = datetime.utcnow().month
    new_users_this_month = db.query(User).filter(
        func.extract('month', User.created_at) == current_month
    ).count()

    return UserStats(
        total_users=total_users,
        active_users=active_users,
        new_users_this_month=new_users_this_month
    )

def get_category_stats(db: Session):
    # 修复 SQLAlchemy case 语法
    from sqlalchemy import case

    category_stats = db.query(
        Category.name,
        func.count(Book.id).label('book_count'),
        func.sum(case((Book.available_copies > 0, 0), else_=1)).label('borrowed_count')
    ).outerjoin(Book, Category.id == Book.category_id)\
     .group_by(Category.id)\
     .order_by(desc('book_count'))\
     .all()

    return [
        CategoryStats(
            name=name,
            book_count=book_count,
            borrowed_count=borrowed_count
        )
        for name, book_count, borrowed_count in category_stats
    ]

def get_dashboard_stats(db: Session):
    try:
        books_stats = get_book_stats(db)
        borrows_stats = get_borrow_stats(db)
        users_stats = get_user_stats(db)
        categories_stats = get_category_stats(db)

        return DashboardStats(
            books=books_stats,
            borrows=borrows_stats,
            users=users_stats,
            popular_categories=categories_stats
        )
    except Exception as e:
        import traceback
        print(f"Error in get_dashboard_stats: {str(e)}")
        print(traceback.format_exc())
        raise