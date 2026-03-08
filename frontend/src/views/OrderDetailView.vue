<template>
  <section class="page-section">
    <PageHeader eyebrow="订单" title="订单详情" description="查看商品明细、支付信息、收货信息和状态流转历史。" />

    <div v-if="loading" class="panel-card">
      <p class="muted">正在加载订单详情...</p>
    </div>

    <template v-else-if="order">
      <div class="stats-grid compact-grid">
        <StatCard label="订单号" :value="order.order_no" helper="订单编号" />
        <StatCard label="客户" :value="order.customer_name" helper="下单用户" />
        <StatCard label="金额" :value="formatCurrency(order.total_amount)" helper="订单总金额" />
        <StatCard label="状态" :value="formatOrderStatus(order.status)" helper="当前状态" />
      </div>

      <div class="feature-grid">
        <article class="panel-card">
          <h3>收货信息</h3>
          <p>{{ order.shipping_address.receiver_name }} / {{ order.shipping_address.phone }}</p>
          <p class="muted">{{ order.shipping_address.province }}{{ order.shipping_address.city }}{{ order.shipping_address.district }}{{ order.shipping_address.detail }}</p>
        </article>
        <article class="panel-card">
          <h3>支付信息</h3>
          <p>方式：{{ order.payment_info.payment_method }}</p>
          <p class="muted">支付状态：{{ order.payment_info.payment_status }}</p>
          <p class="muted">交易号：{{ order.payment_info.transaction_id || '暂无' }}</p>
        </article>
        <article class="panel-card">
          <h3>订单备注</h3>
          <p>{{ order.note || '暂无备注' }}</p>
        </article>
        <article class="panel-card">
          <h3>物流信息</h3>
          <p>物流公司：{{ order.logistics_info?.carrier || '待发货' }}</p>
          <p class="muted">运单号：{{ order.logistics_info?.tracking_no || '暂无' }}</p>
          <p class="muted">发货时间：{{ formatDateTime(order.logistics_info?.shipped_at) }}</p>
        </article>
      </div>

      <div class="table-card">
        <h3>购买商品</h3>
        <table class="data-table">
          <thead>
            <tr>
              <th>商品</th>
              <th>图片</th>
              <th>SKU</th>
              <th>数量</th>
              <th>单价</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in order.items" :key="item.sku_id">
              <td>{{ item.product_name }}</td>
              <td>
                <img v-if="item.image_url" :src="resolveAsset(item.image_url)" alt="" class="thumb-image" />
                <span v-else class="muted">暂无图片</span>
              </td>
              <td>{{ item.sku_title }} / {{ item.sku_id }}</td>
              <td>{{ item.quantity }}</td>
              <td>{{ formatCurrency(item.unit_price) }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="table-card">
        <h3>状态历史</h3>
        <div class="timeline">
          <div v-for="(history, index) in order.status_history" :key="index" class="timeline-item">
            <div class="timeline-dot"></div>
            <div>
              <p><strong>{{ history.from_status ? formatOrderStatus(history.from_status) : '初始状态' }}</strong> -> <strong>{{ formatOrderStatus(history.to_status) }}</strong></p>
              <p class="muted">操作人：{{ history.changed_by }} | {{ formatDateTime(history.changed_at) }}</p>
              <p class="muted">{{ history.note || '无备注' }}</p>
            </div>
          </div>
        </div>
      </div>
    </template>

    <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'

import PageHeader from '../components/PageHeader.vue'
import StatCard from '../components/StatCard.vue'
import { fetchOrderDetail } from '../api/orders'
import { formatCurrency, formatDateTime, formatOrderStatus } from '../utils/formatters'

const route = useRoute()
const loading = ref(true)
const errorMessage = ref('')
const order = ref(null)

async function loadDetail() {
  loading.value = true
  errorMessage.value = ''
  try {
    const result = await fetchOrderDetail(route.params.id)
    order.value = result.data
  } catch (error) {
    errorMessage.value = error.message || '加载订单详情失败'
  } finally {
    loading.value = false
  }
}

function resolveAsset(path) {
  if (!path) return ''
  return path.startsWith('http') ? path : `http://127.0.0.1:8000${path}`
}

onMounted(loadDetail)
</script>
