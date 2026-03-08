<template>
  <section class="page-section">
    <PageHeader
      eyebrow="商家工作台"
      title="店铺首页"
      description="围绕订单、商品、营销、客服和经营数据组织的一体化后台工作台。"
    >
      <div class="toolbar-pills">
        <span class="toolbar-pill">园艺电商</span>
        <span class="toolbar-pill">MongoDB 商品模型</span>
        <span class="toolbar-pill">AI 客服就绪</span>
      </div>
    </PageHeader>

    <section class="hero-board">
      <div class="hero-copy">
        <p class="eyebrow">今日待办</p>
        <h3>围绕出单、补货、活动和客服快速处理</h3>
        <p>这个首页参考真实卖家中心的工作台方式，把最需要处理的待办事项和关键指标集中到第一屏。</p>
      </div>
      <div class="hero-metrics">
        <div>
          <span>待付款订单</span>
          <strong>{{ overview.pending_payment_orders }}</strong>
        </div>
        <div>
          <span>待出货订单</span>
          <strong>{{ overview.pending_shipment_orders }}</strong>
        </div>
        <div>
          <span>未读聊天</span>
          <strong>{{ overview.unread_chats }}</strong>
        </div>
      </div>
    </section>

    <div class="stats-grid compact-grid">
      <StatCard label="运输中订单" :value="String(overview.shipped_orders)" helper="需要跟进物流异常与签收情况" />
      <StatCard label="退货/退款中" :value="String(overview.refunding_orders)" helper="优先处理售后，避免差评升级" />
      <StatCard label="上架商品" :value="String(overview.active_products)" helper="当前店铺可售商品总量" />
      <StatCard label="低库存商品" :value="String(overview.low_stock_products)" helper="建议尽快补货或下架" />
    </div>

    <div class="feature-grid">
      <article class="feature-card shortcut-card">
        <h3>订单</h3>
        <p>查看我的订单、处理出货、追踪退款与物流设置。</p>
        <div class="table-actions">
          <RouterLink class="table-button" to="/orders">我的订单</RouterLink>
          <RouterLink class="table-button" to="/returns">退货/退款/取消</RouterLink>
          <RouterLink class="table-button" to="/logistics">物流设置</RouterLink>
        </div>
      </article>
      <article class="feature-card shortcut-card">
        <h3>商品</h3>
        <p>管理店铺商品、发布新品、维护商品设置和展示信息。</p>
        <div class="table-actions">
          <RouterLink class="table-button" to="/products">店铺商品</RouterLink>
          <RouterLink class="table-button" to="/products/create">添加商品</RouterLink>
          <RouterLink class="table-button" to="/product-settings">商品设置</RouterLink>
        </div>
      </article>
      <article class="feature-card shortcut-card">
        <h3>营销中心</h3>
        <p>关注活动预算、优惠券投放、站内广告和转化目标。</p>
        <div class="table-actions">
          <RouterLink class="table-button" to="/marketing">营销中心</RouterLink>
          <RouterLink class="table-button" to="/ads">广告</RouterLink>
          <RouterLink class="table-button" to="/coupons">优惠券</RouterLink>
        </div>
      </article>
      <article class="feature-card shortcut-card">
        <h3>客户服务</h3>
        <p>集中回复聊天、调用 AI 建议、处理评论和售后问题。</p>
        <div class="table-actions">
          <RouterLink class="table-button" to="/chat">聊天管理</RouterLink>
          <RouterLink class="table-button" to="/after-sales">AI 智能客服</RouterLink>
          <RouterLink class="table-button" to="/reviews">评论管理</RouterLink>
        </div>
      </article>
      <article class="feature-card shortcut-card">
        <h3>数据</h3>
        <p>查看 GMV、客单价、退款率以及主要品类、主要渠道表现。</p>
        <div class="table-actions">
          <RouterLink class="table-button" to="/analytics">商业分析</RouterLink>
        </div>
      </article>
      <article class="feature-card shortcut-card">
        <h3>店铺与设置</h3>
        <p>维护店铺信息、店铺装修、店员配置、账号和权限中心。</p>
        <div class="table-actions">
          <RouterLink class="table-button" to="/store-settings">店铺设置</RouterLink>
          <RouterLink class="table-button" to="/store-decoration">店铺装修</RouterLink>
          <RouterLink class="table-button" to="/staff">店员设置</RouterLink>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive } from 'vue'
import { RouterLink } from 'vue-router'

import PageHeader from '../components/PageHeader.vue'
import StatCard from '../components/StatCard.vue'
import { fetchWorkspaceOverview } from '../api/merchant'

const overview = reactive({
  pending_payment_orders: 0,
  pending_shipment_orders: 0,
  shipped_orders: 0,
  refunding_orders: 0,
  active_products: 0,
  low_stock_products: 0,
  active_campaigns: 0,
  pending_reviews: 0,
  unread_chats: 0,
})

async function loadOverview() {
  const result = await fetchWorkspaceOverview()
  Object.assign(overview, result.data)
}

onMounted(loadOverview)
</script>
