import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.models import create_tables
from db.base import SessionLocal
from services.user import create_user, get_password_hash
from services.category import create_category
from services.book import create_book
from services.operation_log import create_operation_log
from schemas.user import UserCreate
from schemas.category import CategoryCreate
from schemas.book import BookCreate
from db.models.book import BookStatus
from datetime import datetime, timedelta
from sqlalchemy import text

def init_database():
    db = SessionLocal()

    try:
        # 创建表
        print("Creating database tables...")
        create_tables()
        print("Tables created successfully!")

        # 创建默认管理员用户
        print("Creating admin user...")
        admin_user = create_user(db, UserCreate(
            username="admin",
            email="admin@example.com",
            password="admin123",
            full_name="系统管理员",
            role="admin",
            is_active=True
        ))
        print("Admin user created successfully!")

        # 创建示例分类
        print("Creating sample categories...")
        categories = [
            CategoryCreate(name="文学", description="文学作品、小说、诗歌等"),
            CategoryCreate(name="科技", description="科学技术、计算机、工程等"),
            CategoryCreate(name="历史", description="历史书籍、传记、回忆录等"),
            CategoryCreate(name="艺术", description="美术、音乐、设计等"),
            CategoryCreate(name="教育", description="教材、教辅、考试等"),
            CategoryCreate(name="生活", description="生活、健康、美食等")
        ]

        category_objects = []
        for category in categories:
            db_category = create_category(db, category)
            category_objects.append(db_category)
        print("Categories created successfully!")

        # 创建示例图书
        print("Creating sample books...")
        sample_books = [
            BookCreate(
                isbn="9787121234567",
                title="Python编程：从入门到实践",
                author="Eric Matthes",
                publisher="电子工业出版社",
                publish_year=2023,
                category_id=2,
                total_copies=5,
                available_copies=3,
                description="一本优秀的Python入门书籍，适合初学者学习编程。",
                status=BookStatus.AVAILABLE
            ),
            BookCreate(
                isbn="9787115345678",
                title="活着",
                author="余华",
                publisher="人民文学出版社",
                publish_year=2022,
                category_id=1,
                total_copies=10,
                available_copies=7,
                description="余华的经典作品，描述了一个人在中国社会的生存故事。",
                status=BookStatus.AVAILABLE
            ),
            BookCreate(
                isbn="9787302456789",
                title="算法导论",
                author="Thomas H. Cormen",
                publisher="清华大学出版社",
                publish_year=2023,
                category_id=2,
                total_copies=3,
                available_copies=0,
                status=BookStatus.BORROWED
            ),
            BookCreate(
                isbn="9787110345678",
                title="明朝那些事儿",
                author="当年明月",
                publisher="中国社会科学出版社",
                publish_year=2021,
                category_id=3,
                total_copies=8,
                available_copies=5,
                description="以幽默风趣的方式讲述明朝历史的一套丛书。",
                status=BookStatus.AVAILABLE
            ),
            BookCreate(
                isbn="9787535456789",
                title="艺术的故事",
                author="贡布里希",
                publisher="广西美术出版社",
                publish_year=2022,
                category_id=4,
                total_copies=4,
                available_copies=2,
                description="西方艺术史的经典入门书籍。",
                status=BookStatus.AVAILABLE
            ),
            BookCreate(
                isbn="9787100056789",
                title="大学物理",
                author="张三",
                publisher="高等教育出版社",
                publish_year=2023,
                category_id=5,
                total_copies=15,
                available_copies=12,
                description="理工科大学物理课程的经典教材。",
                status=BookStatus.AVAILABLE
            ),
            BookCreate(
                isbn="9787535745678",
                title="舌尖上的中国",
                author="中央电视台",
                publisher="浙江科学技术出版社",
                publish_year=2022,
                category_id=6,
                total_copies=6,
                available_copies=4,
                description="介绍中国各地美食文化的书籍。",
                status=BookStatus.AVAILABLE
            )
        ]

        created_books = []
        for book_data in sample_books:
            book = create_book(db, book_data)
            created_books.append(book)
        print("Books created successfully!")

        # 创建借阅记录
        print("Creating sample borrow records...")
        from services.borrow_record import create_borrow_record

        # 创建一些借阅记录
        borrow_records = [
            # 用户1借阅图书1
            create_borrow_record(
                db=db,
                user_id=admin_user.id,
                book_id=created_books[0].id,
                days=30
            ),
            # 用户1借阅图书2（逾期）
            create_borrow_record(
                db=db,
                user_id=admin_user.id,
                book_id=created_books[1].id,
                days=10  # 10天前借阅，应该已逾期
            ),

            # 更新逾期记录
            db.execute(
                text("UPDATE borrow_records SET due_date = :due_date WHERE id = :id"),
                {"due_date": datetime.utcnow() - timedelta(days=5), "id": 2}
            )
        ]

        db.commit()
        print("Borrow records created successfully!")

        # 创建操作日志
        print("Creating operation logs...")
        create_operation_log(
            db=db,
            user_id=admin_user.id,
            operation_type="INIT",
            operation_data="Database initialized with sample data",
            ip_address="127.0.0.1"
        )
        db.commit()
        print("Operation log created successfully!")

        print("\n" + "="*50)
        print("数据库初始化完成！")
        print("="*50)
        print("\n默认管理员账户：")
        print("用户名: admin")
        print("密码: admin123")
        print("\n系统已创建以下示例数据：")
        print(f"- 1个管理员用户")
        print(f"- {len(categories)}个图书分类")
        print(f"- {len(sample_books)}本示例图书")
        print(f"- 2条借阅记录（其中1条逾期）")
        print("\n请访问 http://localhost:8000/docs 查看API文档")
        print("请访问 http://localhost:3000 使用系统")

    except Exception as e:
        print(f"初始化失败: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_database()