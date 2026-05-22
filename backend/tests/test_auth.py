import pytest
from tests.conftest import client


class TestAuthAPI:
    def test_register_user(self, client):
        """测试用户注册"""
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "full_name": "Test User",
            "password": "testpass123",
            "role": "user"
        }

        response = client.post("/api/v1/user/register", json=user_data)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"
        assert data["role"] == "user"

    def test_register_duplicate_username(self, client):
        """测试注册重复用户名"""
        # 创建第一个用户
        user_data1 = {
            "username": "duplicate",
            "email": "test1@example.com",
            "full_name": "User 1",
            "password": "testpass123",
            "role": "user"
        }
        client.post("/api/v1/user/register", json=user_data1)

        # 尝试创建相同用户名的用户
        user_data2 = {
            "username": "duplicate",
            "email": "test2@example.com",
            "full_name": "User 2",
            "password": "testpass123",
            "role": "user"
        }

        response = client.post("/api/v1/user/register", json=user_data2)
        assert response.status_code == 400
        assert "Username already registered" in response.json()["detail"]

    def test_register_duplicate_email(self, client):
        """测试注册重复邮箱"""
        # 创建第一个用户
        user_data1 = {
            "username": "user1",
            "email": "duplicate@example.com",
            "full_name": "User 1",
            "password": "testpass123",
            "role": "user"
        }
        client.post("/api/v1/user/register", json=user_data1)

        # 尝试创建相同邮箱的用户
        user_data2 = {
            "username": "user2",
            "email": "duplicate@example.com",
            "full_name": "User 2",
            "password": "testpass123",
            "role": "user"
        }

        response = client.post("/api/v1/user/register", json=user_data2)
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    def test_login_success(self, client):
        """测试登录成功"""
        # 先注册用户
        user_data = {
            "username": "loginuser",
            "email": "login@example.com",
            "full_name": "Login User",
            "password": "loginpass123",
            "role": "user"
        }
        client.post("/api/v1/user/register", json=user_data)

        # 登录
        response = client.post("/api/v1/user/login?username=loginuser&password=loginpass123")
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["username"] == "loginuser"

    def test_login_wrong_password(self, client):
        """测试登录密码错误"""
        # 注册用户
        user_data = {
            "username": "wrongpassuser",
            "email": "wrongpass@example.com",
            "full_name": "Wrong Pass User",
            "password": "correctpass123",
            "role": "user"
        }
        client.post("/api/v1/user/register", json=user_data)

        # 使用错误密码登录
        response = client.post("/api/v1/user/login?username=wrongpassuser&password=wrongpass")
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]

    def test_login_nonexistent_user(self, client):
        """测试登录不存在的用户"""
        response = client.post("/api/v1/user/login?username=nonexistent&password=any")
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]

    def test_get_me(self, client):
        """测试获取当前用户信息"""
        # 注册并登录
        user_data = {
            "username": "getmeuser",
            "email": "getme@example.com",
            "full_name": "Get Me User",
            "password": "getmepass123",
            "role": "user"
        }
        client.post("/api/v1/user/register", json=user_data)

        login_response = client.post("/api/v1/user/login?username=getmeuser&password=getmepass123")
        token = login_response.json()["access_token"]

        # 获取当前用户信息
        response = client.get(
            "/api/v1/user/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "getmeuser"
        assert data["email"] == "getme@example.com"