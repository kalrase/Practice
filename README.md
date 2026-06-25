# 答题系统 (Quiz System)

一个功能完整的在线答题系统，支持Excel题库导入、移动端答题、PC端管理后台、倒计时自动交卷、分数统计排名等功能。

## ✨ 功能特性

### 📚 题库管理
- **Excel批量导入**：支持.xlsx格式导入单选题和多选题
- **题目管理**：支持题目的增删改查操作
- **模板下载**：提供标准Excel模板，规范导入格式

### 📝 试卷管理
- **创建试卷**：设置试卷名称、描述、考试时长、题目数量
- **访问模式**：
  - **开放模式**：无需登录，任何人都可以答题
  - **登录模式**：需要注册登录后才能答题
- **题目关联**：从题库中选择题目添加到试卷
- **状态控制**：启用/禁用试卷

### 🎯 答题功能
- **倒计时**：每份试卷设置独立的考试时长
- **自动交卷**：时间到自动提交答卷
- **即时评分**：提交后立即显示分数和正确率
- **答题卡**：支持快速跳转到任意题目
- **答案查看**：答题完成后可查看正确答案和解析

### 👥 用户系统
- **注册登录**：支持用户名密码注册登录
- **用户管理**：管理员可管理所有用户账号
- **状态控制**：启用/禁用用户账号

### 📊 统计分析
- **试卷统计**：答题人数、平均分、最高分、最低分、及格率
- **用户统计**：答题次数、总得分、平均分、最高分
- **排名系统**：按得分和用时进行排名
- **数据图表**：可视化展示统计数据

### 📱 双端支持
- **H5移动端**：Vue 3 + Vant 4，响应式设计，支持手机和平板
- **PC管理后台**：Vue 3 + Element Plus，功能完整的管理界面

### 🐳 Docker部署
- **一键部署**：docker-compose一键启动所有服务
- **数据库集成**：MySQL 8.0自动初始化
- **Nginx反向代理**：前后端分离部署

---

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| **后端** | Python 3.11 + FastAPI + SQLAlchemy + Pydantic |
| **H5前端** | Vue 3 + Vant 4 + Pinia + Vue Router |
| **管理后台** | Vue 3 + Element Plus + Pinia + Vue Router |
| **数据库** | MySQL 8.0 |
| **部署** | Docker + Docker Compose + Nginx |

---

## 🤔 技术选型说明

### 为什么后端选择 Python？

#### 核心优势

| 优势 | 说明 |
|------|------|
| **Excel处理能力强** | pandas + openpyxl 处理Excel非常方便，代码简洁，这是选择Python的核心原因 |
| **开发效率高** | 语法简洁，代码量少，同样的功能代码量通常是Java的1/3-1/5 |
| **AI/ML生态完善** | 如果未来需要智能出题、自动评分等功能，Python生态最完善 |
| **学习曲线低** | 团队上手快，维护成本低 |
| **FastAPI性能优秀** | 基于异步框架，性能接近Node.js，远超Flask/Django |

#### 代码对比示例

**Python处理Excel（简洁）：**
```python
import pandas as pd

# 读取Excel
df = pd.read_excel('题库.xlsx')

# 遍历题目
for _, row in df.iterrows():
    question = {
        'type': row['题目类型'],
        'content': row['题目内容'],
        'answer': row['正确答案']
    }
```

**Java处理Excel（繁琐）：**
```java
FileInputStream file = new FileInputStream("题库.xlsx");
Workbook workbook = new XSSFWorkbook(file);
Sheet sheet = workbook.getSheetAt(0);
for (Row row : sheet) {
    // 大量样板代码...
}
```

#### 与其他语言对比

| 语言 | 开发效率 | 运行性能 | Excel处理 | 适用场景 |
|------|---------|---------|-----------|---------|
| **Python** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 数据处理、快速原型、AI |
| **Java** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 企业级、高并发、微服务 |
| **Node.js** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | 实时应用、API服务 |
| **Go** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ | 高并发、云原生、微服务 |

#### 适用性分析

**本项目选择Python的原因：**

1. **Excel导入是核心功能** - Python的pandas库处理Excel最方便
2. **IO密集型应用** - 答题系统主要是数据库读写，不是CPU密集型，Python性能足够
3. **数据统计分析** - pandas进行数据分析和统计比其他语言方便很多
4. **快速迭代** - 产品初期需要快速验证想法，Python开发效率高
5. **FastAPI框架** - 提供了接近Node.js/Go的性能，同时保持Python的简洁

#### 性能考量

| 指标 | Python (FastAPI) | Java (Spring) | Node.js | Go |
|------|------------------|---------------|---------|-----|
| 请求延迟 | ~10ms | ~5ms | ~8ms | ~3ms |
| 吞吐量 (QPS) | ~5000 | ~10000 | ~8000 | ~15000 |
| 内存占用 | 中等 | 较高 | 较低 | 低 |

> 💡 **说明**：以上数据为基准测试参考值。对于答题系统（日活 < 10万），Python性能完全足够。

#### 何时考虑换语言

| 场景 | 建议语言 | 原因 |
|------|---------|------|
| 日活用户 > 10万 | Java / Go | 需要更高的并发处理能力 |
| 需要实时通信 | Node.js | WebSocket支持更好 |
| 复杂企业级功能 | Java | Spring生态更成熟 |
| 对性能要求极高 | Go / Rust | 编译型语言性能更强 |

#### 扩展策略

如果未来用户量增长，可以采用以下策略：

1. **保持Python + 优化**
   - 添加Redis缓存
   - 使用异步优化
   - 数据库读写分离

2. **微服务拆分**
   - 核心高并发部分用Go重写
   - 数据处理部分保持Python
   - 使用API网关统一管理

---

## 📁 项目结构

```
groupItem/
├── backend/                    # 后端API服务
│   ├── src/
│   │   ├── api/               # API路由
│   │   │   ├── auth.py        # 认证API（登录/注册）
│   │   │   ├── exam.py        # 试卷管理API
│   │   │   ├── answer.py      # 答题API
│   │   │   ├── question.py    # 题目API
│   │   │   ├── question_import.py # Excel导入API
│   │   │   ├── user.py        # 用户管理API
│   │   │   └── stats.py       # 统计分析API
│   │   ├── models/            # 数据库模型
│   │   ├── schemas/           # Pydantic数据模式
│   │   ├── services/          # 业务逻辑层
│   │   ├── config.py          # 配置文件
│   │   ├── database.py        # 数据库连接
│   │   └── main.py            # 应用入口
│   ├── requirements.txt       # Python依赖
│   └── Dockerfile             # 后端Docker配置
├── frontend-h5/                # H5移动端前端
│   ├── src/
│   │   ├── views/             # 页面组件
│   │   │   ├── HomePage.vue   # 首页（试卷列表）
│   │   │   ├── ExamDetail.vue # 试卷详情
│   │   │   ├── AnswerPage.vue # 答题页面
│   │   │   ├── ResultPage.vue # 答题结果
│   │   │   ├── RankingPage.vue # 排名页面
│   │   │   ├── LoginPage.vue  # 登录页面
│   │   │   ├── RegisterPage.vue # 注册页面
│   │   │   └── MinePage.vue   # 个人中心
│   │   ├── components/        # 公共组件
│   │   │   ├── CountdownTimer.vue # 倒计时组件
│   │   │   ├── QuestionCard.vue # 题目卡片
│   │   │   └── AnswerSheet.vue # 答题卡
│   │   ├── api/               # API封装
│   │   ├── stores/            # Pinia状态管理
│   │   └── router/            # 路由配置
│   ├── package.json
│   └── Dockerfile
├── frontend-admin/             # PC管理后台
│   ├── src/
│   │   ├── views/             # 页面组件
│   │   │   ├── DashboardPage.vue # 仪表盘
│   │   │   ├── QuestionList.vue # 题库管理
│   │   │   ├── QuestionImport.vue # 导入题库
│   │   │   ├── ExamList.vue   # 试卷列表
│   │   │   ├── ExamForm.vue   # 创建/编辑试卷
│   │   │   ├── ExamDetail.vue # 试卷详情
│   │   │   ├── UserList.vue   # 用户管理
│   │   │   └── StatsPage.vue  # 统计分析
│   │   ├── components/        # 公共组件
│   │   │   └── AppLayout.vue  # 布局组件
│   │   ├── api/               # API封装
│   │   └── router/            # 路由配置
│   ├── package.json
│   └── Dockerfile
├── database/
│   └── init.sql               # 数据库初始化脚本
├── nginx/                      # Nginx配置
│   ├── nginx-h5.conf          # H5前端配置
│   └── nginx-admin.conf       # 管理后台配置
├── docker-compose.yml          # Docker编排配置
├── .env.example                # 环境变量示例
└── README.md                   # 项目文档
```

---

## 🚀 快速开始

### 方式一：Docker一键部署（推荐）

#### 1. 环境要求
- Docker 20.10+
- Docker Compose v2

#### 2. 部署步骤

```bash
# 1. 进入项目目录
cd E:\project\groupItem

# 2. 复制环境变量配置文件
cp .env.example .env

# 3. 修改环境变量（可选）
# 编辑 .env 文件，修改数据库密码、JWT密钥等

# 4. 一键启动所有服务
docker-compose up -d --build

# 5. 查看服务状态
docker-compose ps

# 6. 查看日志（可选）
docker-compose logs -f
```

#### 3. 访问系统

| 服务 | 地址 | 说明 |
|------|------|------|
| H5答题端 | http://localhost | 移动端答题界面 |
| 管理后台 | http://localhost:81 | PC端管理界面 |
| API文档 | http://localhost:8000/api/docs | Swagger API文档 |
| 数据库 | localhost:3306 | MySQL数据库 |

#### 4. 默认账号

**管理员账号：**
- 用户名：`admin`
- 密码：`admin123`

---

### 方式二：本地开发

#### 1. 环境要求
- Python 3.11+
- Node.js 18+
- MySQL 8.0

#### 2. 后端启动

```bash
# 1. 进入后端目录
cd backend

# 2. 创建Python虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 配置环境变量
# 编辑 config/.env 文件，配置数据库连接等信息

# 6. 初始化数据库
# 执行 database/init.sql 脚本创建表结构和默认数据

# 7. 启动后端服务
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

#### 3. H5前端启动

```bash
# 1. 进入H5前端目录
cd frontend-h5

# 2. 安装依赖
npm install

# 3. 启动开发服务器
npm run dev
```

#### 4. 管理后台启动

```bash
# 1. 进入管理后台目录
cd frontend-admin

# 2. 安装依赖
npm install

# 3. 启动开发服务器
npm run dev
```

---

## 📋 Excel题库导入

### 模板格式

创建Excel文件（.xlsx格式），按照以下格式填写题目：

| A列 | B列 | C列 | D列 | E列 | F列 | G列 | H列 |
|-----|-----|-----|-----|-----|-----|-----|-----|
| 题目类型 | 题目内容 | 选项A | 选项B | 选项C | 选项D | 正确答案 | 分值 |
| 单选 | 以下哪个是中国的首都？ | 北京 | 上海 | 广州 | 深圳 | A | 1 |
| 多选 | 以下哪些是水果？ | 苹果 | 白菜 | 香蕉 | 胡萝卜 | AC | 2 |

### 字段说明

| 列 | 字段名 | 必填 | 说明 |
|----|--------|------|------|
| A | 题目类型 | ✅ | `单选` 或 `多选` |
| B | 题目内容 | ✅ | 题目文本 |
| C | 选项A | ✅ | 第一个选项 |
| D | 选项B | ✅ | 第二个选项 |
| E | 选项C | ❌ | 第三个选项（可选） |
| F | 选项D | ❌ | 第四个选项（可选） |
| G | 正确答案 | ✅ | 单选：A/B/C/D<br>多选：AB/AC/AD/BC/BD/CD/ABC/ABD/ACD/BCD/ABCD |
| H | 分值 | ❌ | 默认为1分 |

### 导入步骤

1. 登录管理后台（http://localhost:81）
2. 进入「题库管理」→「导入题库」
3. 点击「下载模板」获取Excel模板
4. 按照模板格式填写题目
5. 拖拽或点击上传Excel文件
6. 点击「预览数据」检查解析结果
7. 点击「开始导入」完成导入

---

## 📖 使用指南

### 管理员操作

#### 1. 创建试卷
1. 登录管理后台
2. 进入「试卷管理」→「创建试卷」
3. 填写试卷信息：
   - 试卷名称
   - 试卷描述
   - 考试时长（分钟）
   - 抽题数量
   - 访问类型（开放/需要登录）
4. 点击「创建试卷」

#### 2. 添加题目到试卷
1. 进入「试卷管理」，点击试卷的「详情」按钮
2. 点击「添加题目」按钮
3. 从题库中选择题目
4. 点击「添加选中题目」

#### 3. 管理用户
1. 进入「用户管理」
2. 查看用户列表和答题记录
3. 可以启用/禁用用户账号

#### 4. 查看统计
1. 进入「统计分析」
2. 查看试卷统计（答题人数、平均分、及格率等）
3. 查看用户统计（答题次数、平均分等）

### 用户操作

#### 1. 开放模式答题
1. 访问H5答题端（http://localhost）
2. 选择「开放考试」标签
3. 选择要答的试卷
4. 点击「开始答题」
5. 输入姓名（可选）
6. 开始答题，完成后提交

#### 2. 登录模式答题
1. 访问H5答题端
2. 点击「我的」进行登录或注册
3. 选择「登录考试」标签
4. 选择要答的试卷
5. 开始答题，完成后提交

#### 3. 查看结果和排名
1. 答题完成后自动跳转到结果页面
2. 查看得分、正确率、用时
3. 点击「查看排名」查看排行榜

---

## ⚙️ 配置说明

### 环境变量配置

创建 `.env` 文件（可从 `.env.example` 复制）：

```env
# 数据库配置
MYSQL_ROOT_PASSWORD=root_password_change_me
MYSQL_DATABASE=groupitem
MYSQL_USER=groupitem
MYSQL_PASSWORD=groupitem_password_change_me

# 后端配置
APP_NAME=答题系统
APP_ENV=production
APP_DEBUG=false
APP_SECRET_KEY=your-secret-key-here

# JWT配置
JWT_SECRET_KEY=your-jwt-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440

# 数据库连接
DB_HOST=mysql
DB_PORT=3306
DB_USER=groupitem
DB_PASSWORD=groupitem_password_change_me
DB_NAME=groupitem

# CORS配置
CORS_ORIGINS=["http://localhost","http://localhost:80","http://localhost:81"]
```

### 端口配置

在 `docker-compose.yml` 中可以修改端口映射：

```yaml
services:
  mysql:
    ports:
      - "3306:3306"    # MySQL端口
  
  backend:
    ports:
      - "8000:8000"    # 后端API端口
  
  frontend-h5:
    ports:
      - "80:80"        # H5前端端口
  
  frontend-admin:
    ports:
      - "81:80"        # 管理后台端口
```

---

## 🔧 常用命令

### Docker相关

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose down

# 重启服务
docker-compose restart

# 查看日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend

# 重新构建并启动
docker-compose up -d --build

# 进入容器
docker-compose exec backend bash
docker-compose exec mysql mysql -u root -p
```

### 数据库相关

```bash
# 备份数据库
docker-compose exec mysql mysqldump -u root -p groupitem > backup.sql

# 恢复数据库
docker-compose exec -T mysql mysql -u root -p groupitem < backup.sql

# 连接数据库
docker-compose exec mysql mysql -u groupitem -p groupitem
```

---

## 🐛 常见问题

### 1. Docker启动失败
**问题**：端口被占用
**解决**：修改 `docker-compose.yml` 中的端口映射，或关闭占用端口的程序

### 2. 数据库连接失败
**问题**：后端无法连接数据库
**解决**：
- 检查MySQL容器是否正常运行：`docker-compose ps`
- 检查数据库配置是否正确
- 等待MySQL完全启动（首次启动需要30秒左右）

### 3. Excel导入失败
**问题**：导入题目时出错
**解决**：
- 检查Excel格式是否符合模板要求
- 确保题目类型是「单选」或「多选」
- 确保答案格式正确（单选：A/B/C/D，多选：AB/AC等）

### 4. 前端无法访问
**问题**：浏览器无法打开页面
**解决**：
- 检查容器是否正常运行
- 检查端口是否正确映射
- 清除浏览器缓存后重试

---

## 📄 API接口文档

启动后端服务后，访问以下地址查看API文档：

- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

### 主要API接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/auth/register` | POST | 用户注册 |
| `/api/auth/login` | POST | 用户登录 |
| `/api/auth/me` | GET | 获取当前用户信息 |
| `/api/exams` | GET | 获取试卷列表 |
| `/api/exams/{id}` | GET | 获取试卷详情 |
| `/api/exams/{id}/start` | POST | 开始答题 |
| `/api/answers/{id}/submit` | POST | 提交答卷 |
| `/api/answers/{id}` | GET | 获取答题结果 |
| `/api/exams/{id}/ranking` | GET | 获取排名 |
| `/api/questions/import` | POST | 导入题库 |
| `/api/users` | GET | 用户列表（管理员） |
| `/api/stats/overview` | GET | 统计概览（管理员） |

---

## 📝 更新日志

### v1.0.0 (2024-01-01)
- ✨ 初始版本发布
- ✨ 支持Excel题库导入
- ✨ H5移动端答题
- ✨ PC管理后台
- ✨ 倒计时自动交卷
- ✨ 分数统计排名
- ✨ Docker一键部署

---

## 📮 联系方式

如有问题或建议，请联系项目维护者。

---

## 📄 许可证

本项目仅供内部使用。
