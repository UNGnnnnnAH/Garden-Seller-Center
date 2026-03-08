<template>
  <section class="page-section">
    <PageHeader eyebrow="数据" title="商业分析" description="查看店铺 GMV、客单价、退款率，以及高表现品类和主要渠道。"/>

    <div class="stats-grid compact-grid">
      <StatCard label="GMV" :value="formatCurrency(analytics.gmv)" helper="累计成交额" />
      <StatCard label="支付订单" :value="String(analytics.paid_orders)" helper="已完成支付的订单数量" />
      <StatCard label="客单价" :value="formatCurrency(analytics.avg_order_value)" helper="GMV / 支付订单" />
      <StatCard label="退款率" :value="`${analytics.refund_rate}%`" helper="退款单量占总单量比例" />
    </div>

    <div class="feature-grid">
      <article class="feature-card">
        <h3>主要品类</h3>
        <div class="tag-list">
          <span v-for="item in analytics.top_categories" :key="item" class="detail-tag detail-tag--light">{{ item }}</span>
        </div>
      </article>
      <article class="feature-card">
        <h3>主要渠道</h3>
        <div class="tag-list">
          <span v-for="item in analytics.top_channels" :key="item" class="detail-tag detail-tag--light">{{ item }}</span>
        </div>
      </article>
      <article class="feature-card">
        <h3>运营建议</h3>
        <p>如果退款率上升，优先联动物流设置、评论管理和 AI 客服页面，快速定位履约或商品描述问题。</p>
      </article>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import StatCard from '../components/StatCard.vue'
import { fetchBusinessAnalytics } from '../api/merchant'
import { formatCurrency } from '../utils/formatters'

const analytics = reactive({
  gmv: 0,
  paid_orders: 0,
  avg_order_value: 0,
  refund_rate: 0,
  top_categories: [],
  top_channels: [],
})

async function loadAnalytics() {
  const result = await fetchBusinessAnalytics()
  Object.assign(analytics, result.data)
}

onMounted(loadAnalytics)
</script>
