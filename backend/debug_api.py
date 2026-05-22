#!/usr/bin/env python3
import sys
import os

# 添加路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db.base import SessionLocal
from services.stats import get_dashboard_stats
from schemas.stats import DashboardStats

print("=== 测试开始 ===")

try:
    # 测试数据库连接
    print("1. 连接数据库...")
    db = SessionLocal()

    # 获取统计数据
    print("2. 获取dashboard统计...")
    result = get_dashboard_stats(db)
    print(f"   类型: {type(result)}")
    print(f"   内容: {result}")

    # 尝试转换为字典
    print("3. 转换为字典...")
    if hasattr(result, 'model_dump'):
        dict_result = result.model_dump()
    elif hasattr(result, 'dict'):
        dict_result = result.dict()
    else:
        dict_result = dict(result)

    print(f"   字典类型: {type(dict_result)}")
    print(f"   字典内容: {dict_result}")

    # 验证JSON序列化
    print("4. 测试JSON序列化...")
    import json
    json_str = json.dumps(dict_result)
    print(f"   JSON序列化成功，长度: {len(json_str)}")

    db.close()
    print("=== 测试成功 ===")

except Exception as e:
    import traceback
    print(f"错误: {str(e)}")
    print(traceback.format_exc())
    if 'db' in locals():
        db.close()