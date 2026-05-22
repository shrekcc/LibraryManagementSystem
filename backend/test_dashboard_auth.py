#!/usr/bin/env python3
import requests
import json

# 测试登录获取token
login_url = "http://localhost:8001/api/v1/user/login"
login_data = {
    "username": "admin",
    "password": "admin123"
}

print("1. 测试登录:")
try:
    response = requests.post(login_url, json=login_data)
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        token_data = response.json()
        token = token_data.get("access_token")
        print("登录成功，获取到token")

        # 使用token测试dashboard
        dashboard_url = "http://localhost:8001/api/v1/stats/dashboard"
        headers = {"Authorization": f"Bearer {token}"}

        print("\n2. 测试dashboard API:")
        response = requests.get(dashboard_url, headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
    else:
        print(f"登录失败: {response.text}")
except Exception as e:
    print(f"请求错误: {e}")