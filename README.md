# 借贷指标查询系统

一个基于 Django + Vue.js 的企业风险评估和借贷决策支持系统，提供企业信息查询、风险评估、数据可视化等功能。

## 系统概述

本系统主要用于金融机构对企业客户进行风险评估和借贷决策，通过整合企业基本信息、司法案件数据、执行记录等多维度数据，为放贷决策提供科学依据。

### 核心功能

- **企业信息管理** - 企业基本信息查询、详情展示
- **风险评估** - 基于多维度指标的智能风险评估
- **司法案件分析** - 立案、裁判、执行记录统计分析
- **地理分布可视化** - 企业地理位置分布地图展示
- **数据统计分析** - 多维度数据统计和趋势分析
- **用户权限管理** - 基于角色的用户权限控制
- **数据导入导出** - 批量数据导入和报告导出

## 技术架构

### 后端技术栈
- **框架**: Django 5.2.3 + Django REST Framework
- **数据库**: MySQL 8.0+
- **缓存**: Redis
- **任务队列**: Celery
- **认证**: JWT (Simple JWT)
- **API文档**: Django REST Framework

### 前端技术栈
- **框架**: Vue.js 3.4+
- **路由**: Vue Router 4.2+
- **状态管理**: Pinia 2.1+
- **UI组件**: Element Plus 2.5+
- **图表**: ECharts 5.4+
- **地图**: 高德地图 API
- **构建工具**: Vite 5.0+

## 快速开始

### 环境要求

- Python 3.8+
- Node.js 16+
- MySQL 8.0+
- Redis 6.0+

### 后端部署

1. **克隆项目**
```bash
git clone <repository-url>
cd lending-indicator-query-system
```

2. **创建虚拟环境**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境变量**
```bash
# 创建 .env 文件
cp .env.example .env
# 编辑 .env 文件，配置数据库连接等信息
```

5. **数据库配置**
```bash
# 创建数据库
mysql -u root -p
CREATE DATABASE lending_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 执行数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser
```

6. **启动服务**
```bash
# 启动 Django 开发服务器
python manage.py runserver

# 启动 Celery (新终端)
celery -A Lending_indicator_query_system worker -l info

# 启动 Redis
redis-server
```

### 前端部署

1. **进入前端目录**
```bash
cd frontend
```

2. **安装依赖**
```bash
npm install
```

3. **启动开发服务器**
```bash
npm run dev
```

4. **构建生产版本**
```bash
npm run build
```

## 系统配置

### 数据库配置

在 `.env` 文件中配置数据库连接：

```env
DB_NAME=lending_system
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
```

### Redis 配置

```env
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
```

### 地图 API 配置

在前端项目中配置高德地图 API Key：

```javascript
// frontend/src/config/map.js
export const AMAP_KEY = 'your_amap_api_key'
```

## 系统模块

### 1. 用户管理模块 (`apps/users`)
- 用户注册、登录、权限管理
- 支持管理员和普通用户角色
- JWT 认证机制

### 2. 企业信息模块 (`apps/companies`)
- 企业基本信息管理
- 统一社会信用代码查询
- 企业地理位置信息
- 司法案件记录

### 3. 风险评估模块 (`apps/risk_assessment`)
- 多维度风险指标计算
- 智能风险等级评定
- 放贷建议生成
- 评估报告导出

### 4. 权限管理模块 (`apps/permissions`)
- 基于角色的权限控制
- 功能模块访问权限
- 数据访问权限

## API 接口

### 认证接口
```
POST /api/auth/login/          # 用户登录
POST /api/auth/refresh/        # 刷新Token
POST /api/auth/logout/         # 用户登出
```

### 企业信息接口
```
GET  /api/companies/           # 企业列表
GET  /api/companies/{id}/      # 企业详情
POST /api/companies/search/    # 企业搜索
```

### 风险评估接口
```
POST /api/risk/assess/         # 创建风险评估
GET  /api/risk/reports/        # 评估报告列表
GET  /api/risk/reports/{id}/   # 评估报告详情
```

## 数据模型

### 企业信息模型
- 基本信息：企业名称、统一社会信用代码、法定代表人
- 注册信息：注册资本、成立日期、经营范围
- 地址信息：注册地址、经营地址、坐标信息
- 状态信息：经营状态、企业类型、企业规模

### 风险指标模型
- 司法风险：立案次数、涉案金额、执行记录
- 时间维度：近1年、近2年、近3年数据
- 评估结果：风险得分、风险等级、放贷建议

## 部署说明

### 生产环境部署

1. **使用 Gunicorn 部署 Django**
```bash
pip install gunicorn
gunicorn Lending_indicator_query_system.wsgi:application --bind 0.0.0.0:8000
```

2. **使用 Nginx 反向代理**
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }
}
```

3. **配置 SSL 证书**
```bash
# 使用 Let's Encrypt
certbot --nginx -d your-domain.com
```

### Docker 部署

```dockerfile
# Dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "Lending_indicator_query_system.wsgi:application", "--bind", "0.0.0.0:8000"]
```

```yaml
# docker-compose.yml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
  
  db:
    image: mysql:8.0
    environment:
      MYSQL_DATABASE: lending_system
      MYSQL_ROOT_PASSWORD: password
  
  redis:
    image: redis:6.0
```

## 开发指南

### 代码规范
- Python: 遵循 PEP 8 规范
- JavaScript: 使用 ESLint + Prettier
- 提交信息: 遵循 Conventional Commits

### 测试
```bash
# 后端测试
python manage.py test

# 前端测试
npm run test
```

### 数据库迁移
```bash
# 创建迁移文件
python manage.py makemigrations

# 应用迁移
python manage.py migrate

# 查看迁移状态
python manage.py showmigrations
```




