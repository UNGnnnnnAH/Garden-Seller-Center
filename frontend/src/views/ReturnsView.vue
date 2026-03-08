<template>
  <section class="page-section">
    <PageHeader eyebrow="订单" title="退货/退款/取消" description="聚焦售后中的退款、退货和取消订单，方便统一处理。">
      <RouterLink class="secondary-button inline-link" to="/orders">返回我的订单</RouterLink>
    </PageHeader>

    <div class="table-card">
      <p v-if="loading" class="muted">正在加载售后订单...</p>
      <p v-else-if="errorMessage" class="error-text">{{ errorMessage }}</p>
      <table v-else class="data-table">
        <thead>
          <tr>
            <th>订单号</th>
            <th>买家</th>
            <th>状态</th>
            <th>金额</th>
            <th>更新时间</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in items" :key="item.id">
            <td>{{ item.order_no }}</td>
            <td>{{ item.customer_name }}</td>
            <td><span :class="['status-badge', `status-${item.status.toLowerCase()}`]">{{ formatOrderStatus(item.status) }}</span></td>
            <td>{{ formatCurrency(item.total_amount) }}</td>
            <td>{{ formatDateTime(item.updated_at) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'

import PageHeader from '../components/PageHeader.vue'
import { fetchReturnOrders } from '../api/merchant'
import { formatCurrency, formatDateTime, formatOrderStatus } from '../utils/formatters'

const loading = ref(false)
const errorMessage = ref('')
const items = ref([])

async function loadItems() {
  loading.value = true
  try {
    const result = await fetchReturnOrders()
    items.value = result.data.items
  } catch (error) {
    errorMessage.value = error.message || '加载售后订单失败'
  } finally {
    loading.value = false
  }
}

onMounted(loadItems)
</script>
