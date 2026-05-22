import requests
import json

# 测试后端 API
base_url = "http://localhost:8000"

def test_health():
    response = requests.get(f"{base_url}/health")
    print(f"健康检查: {response.status_code}")
    print(f"响应内容: {response.json()}")

def test_login():
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    response = requests.post(f"{base_url}/api/v1/user/login", json=login_data)
    print(f"登录响应: {response.status_code}")
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"获取到令牌: {token[:20]}...")
        return token
    return None

def test_borrow_api(token):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{base_url}/api/v1/borrow/my", headers=headers)
    print(f"我的借阅记录: {response.status_code}")
    if response.status_code == 200:
        print("借阅记录:", response.json())

if __name__ == "__main__":
    test_health()
    token = test_login()
    if token:
        test_borrow_api(token)