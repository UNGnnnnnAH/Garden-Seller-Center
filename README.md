# 绿野商家后台

园艺工具与耗材电商卖家后台，采用前后端分离架构：

- 后端：FastAPI + Motor + MongoDB + Pydantic v2 + JWT + RBAC
- 前端：Vue 3 + Vite

项目目标不是只做接口练习，而是做一个接近真实卖家中心体验的后台工作台，覆盖订单、商品、营销、客服、数据、店铺和设置等模块。

## 功能概览

### 订单
- 我的订单列表
- 状态筛选、关键词搜索、分页
- 订单详情
- 订单状态流转
- 批量发货
- 退货/退款/取消列表
- 后台创建订单
- 创建订单时自动扣减库存

### 商品
- 店铺商品列表
- 商品搜索、分页、空状态
- 添加商品
- 编辑商品
- 商品详情
- 多 SKU 管理
- 图片上传、删除、排序
- 动态属性 `dynamic_attributes`
- 商品发布

### 营销
- 营销中心总览
- 广告活动创建与管理
- 优惠券创建、更新、启停、删除

### 客服
- 聊天管理
- AI 智能客服占位页
- 评论管理与回复

### 店铺与设置
- 店铺设置
- 店铺装修
- 物流设置
- 商品设置
- 店员设置
- 账号管理
- 权限中心

## 项目结构

```text
app/
  core/             配置、数据库、统一响应、安全
  repositories/     数据访问层
  routers/          路由层
  schemas/          Pydantic 模型
  services/         业务逻辑层
frontend/
  src/
    api/            前端接口封装
    components/     通用组件
    router/         前端路由
    stores/         登录态与权限
    utils/          格式化工具
    views/          页面视图
static/
  uploads/products/ 商品图片目录
```

## 本地开发启动

### 1. 安装后端依赖

```powershell
pip install -r requirements.txt
```

### 2. 安装前端依赖

```powershell
cd frontend
npm install
```

### 3. 启动 MongoDB

确保本地 MongoDB 已经运行，默认连接：

```text
mongodb://localhost:27017
```

### 4. 启动后端

```powershell
cd C:\Users\asus\Documents\Playground
uvicorn app.main:app --reload
```

### 5. 启动前端

```powershell
cd C:\Users\asus\Documents\Playground\frontend
npm run dev
```

### 6. 访问地址

- 前端：[http://127.0.0.1:5173](http://127.0.0.1:5173)
- 后端文档：[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## 一键开发启动

项目根目录提供了两个脚本：

- `start.ps1`：同时拉起本地前后端开发进程
- `start-docker.ps1`：使用 Docker Compose 启动整套容器

本地开发版：

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

## 演示账号

- `admin / admin123`
- `ops / ops123456`
- `service_chen / service123`

如果你调整了角色权限，建议退出后重新登录一次。

## 模拟数据在哪里加

如果你想自己补更多样例数据，直接改这些文件：

- 订单样例：[app/repositories/order_repository.py](/C:/Users/asus/Documents/Playground/app/repositories/order_repository.py)
  - 方法：`seed_demo_orders`
- 商品样例：[app/repositories/product_repository.py](/C:/Users/asus/Documents/Playground/app/repositories/product_repository.py)
  - 方法：`seed_demo_products`
- 优惠券样例：[app/repositories/coupon_repository.py](/C:/Users/asus/Documents/Playground/app/repositories/coupon_repository.py)
  - 方法：`seed_demo_coupons`
- 营销、聊天、评论、店员、店铺设置样例：[app/repositories/merchant_repository.py](/C:/Users/asus/Documents/Playground/app/repositories/merchant_repository.py)

建议统一使用这类演示名字：

- 张三
- 李四
- 王五
- 赵六
- 测试买家 A
- 测试买家 B

## Docker 部署文件

项目已经补好这些文件：

- [Dockerfile.backend](/C:/Users/asus/Documents/Playground/Dockerfile.backend)
- [frontend/Dockerfile](/C:/Users/asus/Documents/Playground/frontend/Dockerfile)
- [frontend/nginx.conf](/C:/Users/asus/Documents/Playground/frontend/nginx.conf)
- [docker-compose.yml](/C:/Users/asus/Documents/Playground/docker-compose.yml)
- [.env.example](/C:/Users/asus/Documents/Playground/.env.example)
- [start-docker.ps1](/C:/Users/asus/Documents/Playground/start-docker.ps1)

## Docker 使用步骤

### 1. 先安装并打开 Docker Desktop

确认 Docker Desktop 状态是 `Engine running`。

### 2. 在项目根目录准备环境文件

第一次可以直接复制：

```powershell
Copy-Item .env.example .env
```

如果你想改数据库名或 JWT 密钥，就编辑 `.env`。

### 3. 构建并启动容器

```powershell
docker compose up --build -d
```

或者直接用脚本：

```powershell
powershell -ExecutionPolicy Bypass -File .\start-docker.ps1
```

### 4. 查看容器状态

```powershell
docker compose ps
```

### 5. 查看日志

```powershell
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f mongo
```

### 6. 访问地址

- 前端：[http://127.0.0.1:5173](http://127.0.0.1:5173)
- 后端文档：[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 7. 停止容器

```powershell
docker compose down
```

如果你想连数据库卷一起删：

```powershell
docker compose down -v
```

## 公网试验怎么做

Docker 跑通之后，再做公网访问。顺序通常是：

1. 买一台云服务器
2. 安装 Docker 和 Docker Compose
3. 上传项目代码
4. 执行 `docker compose up --build -d`
5. 开放服务器端口 `80`、`443`、必要时 `8000`
6. 绑定域名
7. 用 Nginx 和 HTTPS 做反向代理

也就是说：

- Docker 解决的是“项目怎么标准化运行”
- 公网访问解决的是“外部怎么访问你的系统”

## 常见问题

### 订单页为空或报错

先检查：

- MongoDB 是否运行
- 后端是否重启到最新代码
- 是否重新登录拿到最新权限

### 退货页为空

当前系统会自动写入 `退款中` 和 `已取消` 订单样例。若仍为空，重启后端后再刷新。

### 页面显示 `Internal Server Error`

优先查看后端日志：

```powershell
docker compose logs -f backend
```

或本地开发窗口里的报错堆栈。

## 项目蓝图文档

更完整的“项目说明 + 给其他 AI 复刻项目的蓝图提示词”见：

- [PROJECT_BLUEPRINT.md](/C:/Users/asus/Documents/Playground/PROJECT_BLUEPRINT.md)
