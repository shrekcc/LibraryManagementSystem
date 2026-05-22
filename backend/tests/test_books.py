import pytest
from fastapi.testclient import TestClient
from tests.conftest import client


class TestBooksAPI:
    @pytest.mark.asyncio
    async def get_auth_headers(self, client, username="admin", password="admin123"):
        """获取认证头部"""
        response = await client.post(f"/api/v1/user/login?username={username}&password={password}")
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    @pytest.mark.asyncio
    async def test_create_book(self, client):
        """测试创建图书"""
        headers = self.get_auth_headers(client)

        book_data = {
            "isbn": "9787121234567",
            "title": "测试图书",
            "author": "测试作者",
            "publisher": "测试出版社",
            "publish_year": 2023,
            "category_id": 1,
            "total_copies": 5,
            "available_copies": 5,
            "location": "A区1层",
            "description": "这是一本测试图书",
            "status": "available"
        }

        response = await client.post("/api/v1/book/", json=book_data, headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "测试图书"
        assert data["author"] == "测试作者"
        assert data["total_copies"] == 5

    @pytest.mark.asyncio
    async def test_get_books(self, client):
        """测试获取图书列表"""
        headers = self.get_auth_headers(client)

        response = await client.get("/api/v1/book/", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_book_by_id(self, client):
        """测试根据ID获取图书"""
        headers = self.get_auth_headers(client)

        # 先创建一本图书
        book_data = {
            "isbn": "9787121234567",
            "title": "测试图书",
            "author": "测试作者",
            "publisher": "测试出版社",
            "publish_year": 2023,
            "category_id": 1,
            "total_copies": 5,
            "available_copies": 5,
            "location": "A区1层",
            "description": "这是一本测试图书",
            "status": "available"
        }
        create_response = await client.post("/api/v1/book/", json=book_data, headers=headers)
        book_id = create_response.json()["id"]

        # 根据ID获取图书
        response = await client.get(f"/api/v1/book/{book_id}", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "测试图书"
        assert data["id"] == book_id

    @pytest.mark.asyncio
    async def test_update_book(self, client):
        """测试更新图书"""
        headers = self.get_auth_headers(client)

        # 先创建一本图书
        book_data = {
            "isbn": "9787121234567",
            "title": "测试图书",
            "author": "测试作者",
            "publisher": "测试出版社",
            "publish_year": 2023,
            "category_id": 1,
            "total_copies": 5,
            "available_copies": 5,
            "location": "A区1层",
            "description": "这是一本测试图书",
            "status": "available"
        }
        create_response = await client.post("/api/v1/book/", json=book_data, headers=headers)
        book_id = create_response.json()["id"]

        # 更新图书
        update_data = {
            "title": "更新后的图书标题",
            "author": "更新后的作者"
        }
        response = await client.put(f"/api/v1/book/{book_id}", json=update_data, headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "更新后的图书标题"
        assert data["author"] == "更新后的作者"

    @pytest.mark.asyncio
    async def test_delete_book(self, client):
        """测试删除图书"""
        headers = self.get_auth_headers(client)

        # 先创建一本图书
        book_data = {
            "isbn": "9787121234567",
            "title": "测试图书",
            "author": "测试作者",
            "publisher": "测试出版社",
            "publish_year": 2023,
            "category_id": 1,
            "total_copies": 5,
            "available_copies": 5,
            "location": "A区1层",
            "description": "这是一本测试图书",
            "status": "available"
        }
        create_response = await client.post("/api/v1/book/", json=book_data, headers=headers)
        book_id = create_response.json()["id"]

        # 删除图书
        response = await client.delete(f"/api/v1/book/{book_id}", headers=headers)
        assert response.status_code == 200

        # 验证图书已被删除
        get_response = await client.get(f"/api/v1/book/{book_id}", headers=headers)
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_search_books(self, client):
        """测试搜索图书"""
        headers = self.get_auth_headers(client)

        # 创建几本测试图书
        books = [
            {
                "isbn": "9787121234567",
                "title": "Vue.js实战",
                "author": "张三",
                "publisher": "电子工业出版社",
                "publish_year": 2023,
                "category_id": 1,
                "total_copies": 5,
                "available_copies": 5,
                "location": "A区1层",
                "description": "Vue.js实战指南",
                "status": "available"
            },
            {
                "isbn": "9787121234568",
                "title": "Python编程",
                "author": "李四",
                "publisher": "电子工业出版社",
                "publish_year": 2023,
                "category_id": 1,
                "total_copies": 3,
                "available_copies": 3,
                "location": "A区2层",
                "description": "Python编程入门",
                "status": "available"
            }
        ]

        for book in books:
            await client.post("/api/v1/book/", json=book, headers=headers)

        # 搜索包含"Vue"的图书
        response = await client.get("/api/v1/book/?search=Vue", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Vue.js实战"

        # 搜索包含"电子"的图书
        response = await client.get("/api/v1/book/?search=电子", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    @pytest.mark.asyncio
    async def test_unauthorized_access(self, client):
        """测试未授权访问"""
        response = await client.get("/api/v1/book/")
        assert response.status_code == 401