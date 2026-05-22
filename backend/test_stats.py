#!/usr/bin/env python3
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db.base import SessionLocal
from services.stats import get_dashboard_stats
from db.models.user import User

# 测试数据库连接和查询
print('Testing database connection...')
db = SessionLocal()
try:
    # 测试基本查询
    users_count = db.query(User).count()
    print(f'Users count: {users_count}')

    # 测试stats函数
    print('Testing get_dashboard_stats...')
    dashboard_stats = get_dashboard_stats(db)
    print('Dashboard stats retrieved successfully!')
    print(f'Books stats: {dashboard_stats.books}')
    print(f'Borrows stats: {dashboard_stats.borrows}')
    print(f'Users stats: {dashboard_stats.users}')
    print(f'Categories count: {len(dashboard_stats.popular_categories)}')

except Exception as e:
    import traceback
    print(f'Error: {str(e)}')
    print(traceback.format_exc())
finally:
    db.close()