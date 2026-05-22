from sqlalchemy.orm import Session
from db.base import SessionLocal, engine
from db.models.user import User
from db.models.book import Book, BookStatus
from db.models.borrow_record import BorrowRecord, BorrowStatus
from core.security import get_password_hash
import datetime

def add_sample_data():
    db = SessionLocal()

    try:
        # 检查是否已有数据
        if db.query(User).count() > 0:
            print("数据已存在，跳过初始化")
            return

        # 创建管理员用户
        admin_user = User(
            username="admin",
            email="admin@library.com",
            hashed_password=get_password_hash("admin123"),
            full_name="管理员",
            role="admin"
        )

        # 创建普通用户
        regular_user = User(
            username="user1",
            email="user1@library.com",
            hashed_password=get_password_hash("password"),
            full_name="张三",
            role="user"
        )

        db.add_all([admin_user, regular_user])
        db.commit()

        # 创建一些图书
        books = [
            Book(
                title="Python编程从入门到实践",
                author="Eric Matthes",
                isbn="9787115428028",
                publisher="人民邮电出版社",
                category="编程",
                total_copies=5,
                available_copies=5,
                status=BookStatus.AVAILABLE,
                description="Python入门经典教程"
            ),
            Book(
                title="算法导论",
                author="Thomas H. Cormen",
                isbn="9787111407010",
                publisher="机械工业出版社",
                category="计算机科学",
                total_copies=3,
                available_copies=3,
                status=BookStatus.AVAILABLE,
                description="计算机算法经典教材"
            ),
            Book(
                title="深入理解计算机系统",
                author="Randal E. Bryant",
                isbn="9787111321330",
                publisher="机械工业出版社",
                category="计算机科学",
                total_copies=2,
                available_copies=2,
                status=BookStatus.AVAILABLE,
                description="计算机系统原理经典教材"
            )
        ]

        db.add_all(books)
        db.commit()

        # 创建一些借阅记录
        borrow_date = datetime.datetime.utcnow() - datetime.timedelta(days=10)
        due_date = borrow_date + datetime.timedelta(days=30)

        borrow_record = BorrowRecord(
            user_id=regular_user.id,
            book_id=books[0].id,
            borrow_date=borrow_date,
            due_date=due_date,
            status=BorrowStatus.ACTIVE
        )

        db.add(borrow_record)
        db.commit()

        print("示例数据添加成功！")
        print(f"管理员账号: admin / admin123")
        print(f"普通用户账号: user1 / password")

    except Exception as e:
        print(f"添加数据时出错: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_sample_data()