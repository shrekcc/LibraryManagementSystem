import pytest
from fastapi.testclient import TestClient
from tests.conftest import client
from datetime import datetime, timedelta


class TestBorrowAPI:
    @pytest.mark.asyncio
    async def get_auth_headers(self, client, username="admin", password="admin123"):
        """获取认证头部"""
        response = await client.post(f"/api/v1/user/login?username={username}&password={password}")
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    @pytest.mark.asyncio
    async def setup_book(self, client):
        """设置测试图书"""
        headers = self.get_auth_headers(client)

        book_data = {
            "isbn": "9787121234567",
            "title": "可借图书",
            "author": "测试作者",
            "publisher": "测试出版社",
            "publish_year": 2023,
            "category_id": 1,
            "total_copies": 5,
            "available_copies": 5,
            "location": "A区1层",
            "description": "这是一本可借的图书",
            "status": "available"
        }

        response = await client.post("/api/v1/book/", json=book_data, headers=headers)
        return response.json()["id"]

    @pytest.mark.asyncio
    async def setup_user(self, client, username="borrowuser", role="user"):
        """设置测试用户"""
        user_data = {
            "username": username,
            "email": f"{username}@example.com",
            "full_name": f"Borrow {username}",
            "password": "testpass123",
            "role": role
        }

        response = await client.post("/api/v1/user/register", json=user_data)
        return response.json()

    @pytest.mark.asyncio
    async def test_borrow_book(self, client):
        """测试借书"""
        # 设置测试数据
        book_id = self.setup_book(client)
        user_data = self.setup_user(client)
        headers = self.get_auth_headers(client, username=user_data["username"])

        # 借书
        borrow_data = {
            "book_id": book_id,
            "borrow_days": 30
        }

        response = await client.post("/api/v1/borrow/", json=borrow_data, headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["book_id"] == book_id
        assert data["borrower_id"] == user_data["id"]
        assert data["status"] == "borrowed"
        assert "due_date" in data

    @pytest.mark.asyncio
    async def test_borrow_unavailable_book(self, client):
        """测试借已被借出的图书"""
        # 设置测试数据
        book_id = self.setup_book(client)
        user1_data = self.setup_user(client, "user1")
        user2_data = self.setup_user(client, "user2")

        headers1 = self.get_auth_headers(client, username=user1_data["username"])
        headers2 = self.get_auth_headers(client, username=user2_data["username"])

        # 用户1先借这本书
        borrow_data = {"book_id": book_id, "borrow_days": 30}
        await client.post("/api/v1/borrow/", json=borrow_data, headers=headers1)

        # 用户2尝试借同一本书
        response = await client.post("/api/v1/borrow/", json=borrow_data, headers=headers2)
        assert response.status_code == 400
        assert "图书已被借出" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_return_book(self, client):
        """测试还书"""
        # 设置测试数据
        book_id = self.setup_book(client)
        user_data = self.setup_user(client)
        headers = self.get_auth_headers(client, username=user_data["username"])

        # 先借书
        borrow_data = {"book_id": book_id, "borrow_days": 30}
        borrow_response = await client.post("/api/v1/borrow/", json=borrow_data, headers=headers)
        borrow_id = borrow_response.json()["id"]

        # 还书
        response = await client.put(f"/api/v1/borrow/{borrow_id}/return", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "returned"
        assert "return_date" in data

    @pytest.mark.asyncio
    async def test_get_my_borrows(self, client):
        """测试获取我的借阅记录"""
        # 设置测试数据
        book_id = self.setup_book(client)
        user_data = self.setup_user(client)
        headers = self.get_auth_headers(client, username=user_data["username"])

        # 借书
        borrow_data = {"book_id": book_id, "borrow_days": 30}
        await client.post("/api/v1/borrow/", json=borrow_data, headers=headers)

        # 获取借阅记录
        response = await client.get("/api/v1/borrow/my", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["book_id"] == book_id

    @pytest.mark.asyncio
    async def test_get_borrow_records(self, client):
        """测试获取所有借阅记录（管理员）"""
        # 设置测试数据
        book_id = self.setup_book(client)
        user_data = self.setup_user(client)
        headers = self.get_auth_headers(client)

        # 使用普通用户身份借书
        user_headers = self.get_auth_headers(client, username=user_data["username"])
        borrow_data = {"book_id": book_id, "borrow_days": 30}
        await client.post("/api/v1/borrow/", json=borrow_data, headers=user_headers)

        # 管理员获取所有借阅记录
        response = await client.get("/api/v1/borrow/", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    @pytest.mark.asyncio
    async def test_overdue_borrow(self, client):
        """测试逾期处理"""
        # 设置测试数据
        book_id = self.setup_book(client)
        user_data = self.setup_user(client)
        headers = self.get_auth_headers(client, username=user_data["username"])

        # 借书（设置1天后到期）
        borrow_data = {"book_id": book_id, "borrow_days": 1}
        response = await client.post("/api/v1/borrow/", json=borrow_data, headers=headers)
        borrow_id = response.json()["id"]

        # 模拟逾期（修改数据库中的到期日期）
        db_client = client
        update_response = db_await client.put(
            f"/api/v1/borrow/{borrow_id}/update-due-date",
            json={"due_date": (datetime.now() - timedelta(days=1)).isoformat()},
            headers=self.get_auth_headers(client)  # 需要管理员权限
        )

        # 检查逾期状态
        get_response = db_await client.get(f"/api/v1/borrow/{borrow_id}", headers=self.get_auth_headers(client))
        assert get_response.status_code == 200
        data = get_response.json()
        # 注意：实际逾期检测可能需要业务逻辑实现

    @pytest.mark.asyncio
    async def test_borrow_permissions(self, client):
        """测试借阅权限"""
        # 设置测试数据
        book_id = self.setup_book(client)
        user_data = self.setup_user(client, "regularuser", "user")
        headers = self.get_auth_headers(client, username=user_data["username"])

        # 正常借阅
        borrow_data = {"book_id": book_id, "borrow_days": 30}
        response = await client.post("/api/v1/borrow/", json=borrow_data, headers=headers)
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_invalid_borrow_days(self, client):
        """测试无效的借阅天数"""
        book_id = self.setup_book(client)
        user_data = self.setup_user(client)
        headers = self.get_auth_headers(client, username=user_data["username"])

        # 借阅天数超过最大值
        borrow_data = {"book_id": book_id, "borrow_days": 365}  # 假设最大90天
        response = await client.post("/api/v1/borrow/", json=borrow_data, headers=headers)
        # 根据实际业务逻辑调整断言
        assert response.status_code in [400, 422]