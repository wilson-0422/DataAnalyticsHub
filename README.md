# DataAnalyticsHub - 数据分析仪表板平台

## 项目简介

DataAnalyticsHub 是一个基于 Web 的数据分析仪表板平台，支持 CSV/JSON 数据导入、SQL 查询构建、图表可视化和报表生成。采用 Python + FastAPI + Jinja2 + SQLite + Chart.js 技术栈构建。

## 功能特性

- **数据导入**: 支持 CSV 和 JSON 格式数据文件上传，自动解析并存储到 SQLite 数据库
- **SQL 查询**: 内置 SQL 查询构建器，支持 SELECT、INSERT、UPDATE、DELETE 等操作，查询历史记录
- **图表可视化**: 基于 Chart.js 的多种图表类型（柱状图、折线图、饼图、环形图、雷达图、极地区域图）
- **报表生成**: 可将多个图表组合成报表，支持添加文字描述
- **用户认证**: 注册/登录功能，JWT Token 认证，权限管理
- **响应式设计**: 基于 Bootstrap 5 的前端界面，适配桌面和移动端

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | FastAPI 0.109 |
| 模板引擎 | Jinja2 |
| 数据库 | SQLite (sqlite3) |
| 前端框架 | Bootstrap 5.3 |
| 图表库 | Chart.js 4.4 |
| 认证 | python-jose (JWT) |
| 密码加密 | SHA-256 + Salt |

## 项目结构

```
repo/
├── main.py                  # FastAPI 入口
├── config.py                # 配置文件
├── database.py              # 数据库连接与初始化
├── seed.py                  # 种子数据
├── requirements.txt         # Python 依赖
├── models/                  # Pydantic 数据模型
│   ├── __init__.py
│   ├── dataset.py
│   ├── query.py
│   ├── chart.py
│   ├── report.py
│   └── user.py
├── services/                # 业务逻辑层
│   ├── __init__.py
│   ├── dataset_service.py
│   ├── query_service.py
│   ├── chart_service.py
│   ├── report_service.py
│   └── user_service.py
├── routes/                  # 路由层
│   ├── __init__.py
│   ├── auth_routes.py
│   ├── dataset_routes.py
│   ├── query_routes.py
│   ├── chart_routes.py
│   └── report_routes.py
├── middleware/               # 中间件
│   ├── __init__.py
│   └── auth.py
├── templates/                # Jinja2 模板
│   ├── base.html
│   ├── index.html
│   ├── auth/
│   ├── datasets/
│   ├── queries/
│   ├── charts/
│   └── reports/
└── static/                   # 静态资源
    ├── css/style.css
    └── js/
        ├── dashboard.js
        ├── chart-builder.js
        └── query-builder.js
```

## 快速开始

### 环境要求

- Python 3.10+
- pip

### 安装依赖

```bash
cd repo
pip install -r requirements.txt
```

### 启动服务

```bash
cd repo
python main.py
```

或使用 uvicorn：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

启动后访问 http://localhost:8000

### 默认账号

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | admin123 | 管理员 |
| demo | demo123 | 普通用户 |

系统首次启动会自动初始化数据库和种子数据，包含：
- 2 个用户账号
- 1 个示例数据集（销售数据，10 行 × 5 列）
- 3 个示例图表（柱状图、饼图、折线图）
- 1 个示例报表

## API 接口

### 认证

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /auth/login | 登录页面 |
| POST | /auth/login | 登录接口 |
| GET | /auth/register | 注册页面 |
| POST | /auth/register | 注册接口 |
| GET | /auth/logout | 退出登录 |

### 数据集

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /datasets/ | 数据集列表 |
| GET | /datasets/upload | 上传页面 |
| POST | /datasets/upload | 上传数据集 |
| GET | /datasets/{id} | 数据集详情 |
| DELETE | /datasets/api/{id} | 删除数据集 |
| GET | /datasets/api/list | API 数据集列表 |

### 查询

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /queries/builder | 查询构建器 |
| POST | /queries/execute | 执行 SQL |
| POST | /queries/save | 保存查询 |
| GET | /queries/{id} | 查询结果 |
| GET | /queries/api/history | 查询历史 |
| GET | /queries/api/schema/{id} | 数据集表结构 |

### 图表

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /charts/ | 图表列表 |
| GET | /charts/create | 创建图表 |
| POST | /charts/api | 创建图表 API |
| GET | /charts/{id} | 查看图表 |
| DELETE | /charts/api/{id} | 删除图表 |

### 报表

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /reports/ | 报表列表 |
| GET | /reports/create | 创建报表 |
| POST | /reports/api | 创建报表 API |
| GET | /reports/{id} | 查看报表 |
| DELETE | /reports/api/{id} | 删除报表 |

## Docker 部署

```bash
docker build -t data-analytics-hub -f Dockerfile ..
docker run -p 8000:8000 -p 22:22 data-analytics-hub
```

## 许可证

MIT License