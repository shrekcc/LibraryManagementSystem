# 图书馆管理系统

一个基于 Python FastAPI + Vue3 的现代化图书馆管理系统。

## 技术栈

### 后端
- **框架**: FastAPI
- **数据库**: SQLite / MySQL
- **ORM**: SQLAlchemy
- **认证**: JWT
- **数据验证**: Pydantic

### 前端
- **框架**: Vue3
- **UI组件**: Element Plus
- **路由**: Vue Router 4
- **状态管理**: Pinia
- **构建工具**: Vite

## 功能特性

### 用户管理
- 用户注册、登录、个人信息修改
- 三种角色：管理员、员工、普通用户
- 基于JWT的身份认证
- 权限控制

### 图书管理
- 图书信息的增删改查
- 图书分类管理
- 图书状态管理（可借、已借出、已预约、损坏、丢失）
- 库存管理
- 图书搜索（书名、作者、ISBN、出版社）

### 借阅管理
- 图书借阅功能
- 图书归还功能
- 借阅记录查看
- 逾期检测和罚款计算
- 借阅权限控制

### 统计分析
- 图书统计（总数、可借、已借出）
- 借阅统计（总数、借阅中、逾期）
- 用户统计
- 分类统计

### 系统管理
- 操作日志记录
- 用户管理（管理员）
- 数据统计（管理员、员工）

## 项目结构

```
LibraryManagementSystem/
├── backend/                 # 后端项目
│   ├── alembic/            # 数据库迁移
│   ├── api/                # API路由
│   │   └── v1/
│   ├── core/               # 核心功能
│   ├── db/                 # 数据库
│   │   ├── models/         # 数据模型
│   │   └── ...
│   ├── schemas/            # 数据验证
│   ├── services/           # 业务逻辑
│   ├── utils/              # 工具函数
│   ├── main.py             # 主程序入口
│   └── requirements.txt    # 依赖包
├── frontend/               # 前端项目
│   ├── src/
│   │   ├── components/     # 组件
│   │   ├── views/          # 页面
│   │   ├── router/         # 路由
│   │   ├── store/          # 状态管理
│   │   └── utils/         # 工具函数
│   └── package.json       # 依赖包
└── README.md               # 项目说明
```

## 安装运行

### 后端启动

1. 进入后端目录：
```bash
cd backend
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 初始化数据库：
```bash
alembic upgrade head
```

4. 启动服务器：
```bash
python main.py
```

后端服务将在 `http://localhost:8000` 启动

### 前端启动

1. 进入前端目录：
```bash
cd frontend
```

2. 安装依赖：
```bash
npm install
```

3. 启动开发服务器：
```bash
npm run dev
```

前端服务将在 `http://localhost:3000` 启动

## API文档

后端启动后，访问 `http://localhost:8000/docs` 查看自动生成的API文档。

## 默认管理员账户

系统默认创建管理员账户：
- 用户名: admin
- 密码: admin123

请登录后及时修改密码。

## 数据库迁移

### 创建新的迁移：
```bash
alembic revision --autogenerate -m "description"
```

### 应用迁移：
```bash
alembic upgrade head
```

### 回滚迁移：
```bash
alembic downgrade -1
```

## 环境变量

创建 `.env` 文件以配置环境变量：

```env
# 数据库URL（可选，默认使用SQLite）
DATABASE_URL=sqlite:///./library.db

# JWT密钥（生产环境请务必修改）
SECRET_KEY=your-secret-key-change-in-production

# 访问令牌过期时间（分钟）
ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

## 部署

### Docker部署

1. 构建后端镜像：
```bash
cd backend
docker build -t library-backend .
```

2. 构建前端镜像：
```bash
cd frontend
docker build -t library-frontend .
```

3. 使用docker-compose编排：
```yaml
version: '3'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/library
    depends_on:
      - db
      
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend
      
  db:
    image: postgres:13
    environment:
      - POSTGRES_DB=library
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### Nginx反向代理配置

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # 后端API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 开发规范

### 代码规范
- Python代码遵循PEP8规范
- Vue组件使用Composition API
- 使用ESLint和Prettier格式化代码

### 提交规范
- feat: 新功能
- fix: 修复bug
- docs: 文档更新
- style: 代码格式化
- refactor: 重构
- test: 测试相关
- chore: 构建或辅助工具变动

## 许可证

MIT License