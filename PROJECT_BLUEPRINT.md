# Gardening Seller Admin Blueprint

这份文档的目标不是简单介绍项目，而是给“另一个 AI / 另一个工程师”一份尽量高密度、可复刻的工程说明书。  
如果要复制这个项目的结构、能力和 UI 方向，可以把这份文档当成大提示词。

## 1. 项目目标

构建一个“垂直领域园艺工具与耗材电商”的商家后台，不做通用 ERP 风格，而是更接近卖家中心工作台：

- 订单模块突出“待处理事务”
- 商品模块突出“店铺商品管理”
- 营销模块突出“活动、广告、优惠券”
- 客服模块突出“聊天、AI 客服、评论”
- 数据模块突出“商业分析”
- 店铺模块突出“店铺设置与装修”
- 设置模块突出“账号、店员、权限”

视觉方向：
- 绿色、柔和、带一点科技感
- 不做廉价深色模板
- 页面以大卡片、浅色背景、圆角和胶囊按钮为主

## 2. 技术栈

### 后端
- Python
- FastAPI
- async/await
- MongoDB
- Motor
- Pydantic v2
- JWT
- RBAC

### 前端
- Vue 3
- Vite
- Vue Router
- 原生 CSS

## 3. 架构要求

必须遵循分层架构：

- `routers/`
  - 只负责 HTTP 输入输出、依赖注入、状态码
- `services/`
  - 只负责业务逻辑编排
- `repositories/`
  - 只负责 MongoDB 读写
- `schemas/`
  - 只负责 Pydantic 输入输出模型
- `core/`
  - 配置、鉴权、数据库连接、统一响应

前后端都要避免“页面有但没动作”：
- 菜单必须尽量对应真实页面
- 页面上的关键按钮必须接接口
- 页面空态要有说明
- 状态、类型、分类等不要直接裸露英文常量给用户

## 4. 核心领域设计

### 4.1 商品
商品采用 SPU/SKU 模型：

- SPU：
  - `name`
  - `subtitle`
  - `category`
  - `product_kind`
  - `brand`
  - `status`
  - `description`
  - `dynamic_attributes`
  - `medias`
- SKU：
  - `sku_id`
  - `title`
  - `price`
  - `discount_price`
  - `inventory`
  - `image_url`
  - `attributes`

MongoDB 的价值在这里体现：
- 机械工具可以有“重量、材质、用途”
- 耗材可以有“包装规格、保质期、适宜季节”
- 滴灌配件可以有“口径、适用软管型号”

### 4.2 订单
订单要有：
- 订单号
- 买家信息
- 商品列表
- 金额
- 支付信息
- 收货地址
- 物流信息
- 状态历史

状态流转建议：
- `PENDING_PAYMENT`
- `PROCESSING`
- `SHIPPED`
- `DELIVERED`
- `CANCELLED`
- `REFUNDING`

### 4.3 营销
营销侧提供：
- 活动列表
- 活动预算
- ROI 目标
- 广告渠道
- 优惠券

### 4.4 客服
客服模块提供：
- 聊天线程
- AI 建议回复
- 评论列表
- 评论回复
- 售后 RAG 占位接口

### 4.5 店铺与设置
- 店铺基础信息
- 店铺装修
- 店员设置
- 账号设置
- 权限中心

## 5. 后端文件职责建议

### `app/core/`
- `config.py`
  - 环境变量和配置读取
- `database.py`
  - MongoDB 客户端管理
- `response.py`
  - 统一 JSON 响应格式
- `security.py`
  - JWT、密码哈希、权限校验

### `app/repositories/`
- `product_repository.py`
  - 商品 CRUD、库存扣减、商品样例数据
- `order_repository.py`
  - 订单 CRUD、状态更新、订单样例数据
- `coupon_repository.py`
  - 优惠券 CRUD、优惠券样例数据
- `merchant_repository.py`
  - 营销活动、聊天、评论、店员、店铺设置、工作台样例数据
- `user_repository.py`
  - 用户查询、创建、更新、登录用户数据
- `rbac_repository.py`
  - 角色、权限、用户分配角色

### `app/services/`
- `product_service.py`
  - 商品创建、列表、详情、图片处理、发布、智能调价
- `order_service.py`
  - 订单列表、详情、状态流转、批量发货、库存扣减
- `coupon_service.py`
  - 优惠券列表、创建、更新、删除
- `merchant_service.py`
  - 工作台总览、店铺设置、聊天、评论、活动、分析
- `user_service.py`
  - 用户创建、更新、列表
- `auth_service.py`
  - 登录逻辑
- `rbac_service.py`
  - 角色权限读取与编辑

### `app/routers/`
- `auth.py`
  - 登录接口
- `product.py`
  - 商品接口
- `order.py`
  - 订单接口
- `coupon.py`
  - 优惠券接口
- `merchant.py`
  - 工作台/店铺/客服/营销/数据接口
- `user.py`
  - 用户接口
- `rbac.py`
  - 角色与权限接口

## 6. 前端页面建议

### 布局壳
- 左侧分组菜单
- 顶部工作台栏
- 主内容区卡片化布局

### 页面清单
- 登录页
- 首页工作台
- 我的订单
- 退货/退款/取消
- 物流设置
- 店铺商品
- 添加商品
- 商品设置
- 商品详情
- 编辑商品
- 营销中心
- 广告
- 优惠券/折扣活动
- 聊天管理
- AI 智能客服
- 评论管理
- 商业分析
- 店铺设置
- 店铺装修
- 店员设置
- 账号管理
- 权限中心

## 7. 前端接口层建议

`frontend/src/api/`
- `http.js`
  - 所有请求统一走这里
  - 要兼容后端非 JSON 报错，避免前端直接崩成 JSON parse error
- `products.js`
- `orders.js`
- `coupons.js`
- `merchant.js`
- `users.js`
- `rbac.js`
- `auth.js`

## 8. UI 设计原则

### 导航
- 一级按业务域分组
- 二级展示具体功能页
- 不要用“系统管理”这种一把梭式命名覆盖一切

### 列表页
- 顶部标题 + 说明
- 筛选栏
- 主列表卡片
- 空态
- 分页
- 操作按钮

### 详情页
- 基础卡片
- 图片卡片
- 明细表格
- 状态历史时间线

### 禁忌
- 不要直接给用户展示英文枚举
- 不要在页面中直接展示 JSON
- 不要只做菜单不做页面
- 不要只做页面不接接口

## 9. 模拟数据策略

样例数据建议全部使用“演示型名字”：
- 张三
- 李四
- 王五
- 赵六
- 测试买家 A
- 测试买家 B

不要使用明显像真人的具体姓名。

建议预置：
- 4~8 笔订单
- 4~8 个商品
- 3~5 张优惠券
- 2~4 个聊天线程
- 2~4 条评论
- 2~3 个营销活动
- 2~3 个店员账号

## 10. 复刻时的关键提示词

如果要交给另一个 AI，可以直接给它这些要求：

1. 使用 `FastAPI + MongoDB + Motor + Pydantic v2 + JWT + RBAC + Vue3 + Vite`
2. 严格采用 `routers/services/repositories/schemas/core` 分层
3. 后台 UI 参考 Shopee / 淘宝卖家中心，而不是通用 CMS
4. 左侧菜单按“订单、商品、营销中心、客户服务、数据、店铺、设置”组织
5. 所有关键按钮都必须可点且接通接口
6. 商品必须支持 `dynamic_attributes` 和多 SKU
7. 订单必须支持状态流转、物流信息、状态历史和批量发货
8. 页面不要展示 JSON，不要直接展示英文枚举
9. 样例数据要丰富，避免空表
10. 风格要绿色柔和、带轻科技感，适合园艺电商

## 11. Docker 与公网部署思路

这个项目后续很适合继续补：
- 后端 `Dockerfile`
- 前端 `Dockerfile`
- `docker-compose.yml`
- Nginx
- `.env.example`

公网试验通常的路径是：
1. 先本地 Docker 跑通
2. 再上云服务器
3. 用 Docker Compose 启动
4. 用 Nginx 暴露 80/443
5. 配域名与 HTTPS

也就是说，Docker 部署不是一句命令就够，通常要新增文件和配置，这部分适合在项目功能稳定后单独完成。
