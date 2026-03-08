<template>
  <section class="page-section">
    <PageHeader eyebrow="订单" title="我的订单" description="支持状态筛选、分页、批量发货和进入订单详情页。">
      <div class="table-actions">
        <RouterLink class="secondary-button inline-link" to="/orders/create">创建订单</RouterLink>
        <button class="primary-button" @click="loadOrders">刷新订单</button>
      </div>
    </PageHeader>

    <section class="tabs-row">
      <button
        v-for="tab in tabs"
        :key="tab.value"
        :class="['tab-pill', { 'tab-pill--active': filters.status === tab.value }]"
        @click="changeStatus(tab.value)"
      >
        {{ tab.label }}
      </button>
    </section>

    <section class="filter-bar">
      <input v-model.trim="filters.keyword" placeholder="搜索订单号、客户名或 SKU" />
      <select v-model="filters.status">
        <option value="">全部状态</option>
        <option value="PENDING_PAYMENT">待付款</option>
        <option value="PROCESSING">待出货</option>
        <option value="SHIPPED">运输中</option>
        <option value="DELIVERED">已完成</option>
        <option value="CANCELLED">已取消</option>
        <option value="REFUNDING">退货/退款中</option>
      </select>
      <select v-model.number="pageSize">
        <option :value="10">10 条/页</option>
        <option :value="20">20 条/页</option>
        <option :value="50">50 条/页</option>
      </select>
      <button class="primary-button" type="button" @click="applyFilters">搜索</button>
      <button class="secondary-button" type="button" @click="resetFilters">重置</button>
    </section>

    <div class="table-card">
      <div class="toolbar">
        <div>
          <strong>{{ total }} 笔订单</strong>
          <p class="muted">已选择 {{ selectedOrderIds.length }} 笔，可批量发货。</p>
        </div>
        <div class="table-actions">
          <input v-model.trim="bulkCarrier" class="compact-select compact-select--input" placeholder="批量物流公司" />
          <button
            class="table-button table-button--accent"
            :disabled="!selectedOrderIds.length || bulkShipping"
            @click="handleBulkShip"
          >
            {{ bulkShipping ? '批量处理中...' : '批量发货' }}
          </button>
        </div>
      </div>

      <p v-if="loading" class="muted">正在加载订单...</p>
      <p v-else-if="errorMessage" class="error-text">{{ errorMessage }}</p>
      <div v-else-if="!orders.length" class="empty-state">
        <strong>当前没有符合条件的订单</strong>
        <p class="muted">你可以调整筛选条件，或者从“创建订单”录入一笔新订单。</p>
      </div>
      <div v-else class="order-list">
        <article v-for="order in orders" :key="order.id" class="order-card">
          <div class="order-card__top">
            <div class="table-actions">
              <input v-model="selectedOrderIds" type="checkbox" :value="order.id" :disabled="order.status !== 'PROCESSING'" />
              <div>
                <strong>订单号 {{ order.order_no }}</strong>
                <p class="table-subtitle">{{ order.customer_name }} · {{ order.channel }}</p>
              </div>
            </div>
            <span :class="['status-badge', `status-${order.status.toLowerCase()}`]">{{ formatOrderStatus(order.status) }}</span>
          </div>
          <div class="order-card__body">
            <div class="order-products">
              <div v-for="item in order.items" :key="`${item.sku_id}-${item.product_name}`" class="order-product-row">
                <div>
                  <strong>{{ item.product_name }}</strong>
                  <p class="table-subtitle">{{ item.sku_title }} · x{{ item.quantity }}</p>
                </div>
                <strong>{{ formatCurrency(item.unit_price) }}</strong>
              </div>
              <p class="table-subtitle" v-if="order.logistics_info?.carrier">
                物流：{{ order.logistics_info.carrier }} / {{ order.logistics_info.tracking_no || '待填写单号' }}
              </p>
            </div>
            <div class="order-actions-panel">
              <p class="muted">买家支付金额</p>
              <strong class="price-strong">{{ formatCurrency(order.total_amount) }}</strong>
              <select v-model="statusDraft[order.id]" class="compact-select">
                <option value="">选择状态</option>
                <option v-for="option in availableStatusOptions(order.status)" :key="option.value" :value="option.value">
                  {{ option.label }}
                </option>
              </select>
              <input
                v-if="statusDraft[order.id] === 'SHIPPED'"
                v-model.trim="carrierDraft[order.id]"
                class="compact-select compact-select--input"
                placeholder="填写物流公司"
              />
              <input
                v-if="statusDraft[order.id] === 'SHIPPED'"
                v-model.trim="trackingDraft[order.id]"
                class="compact-select compact-select--input"
                placeholder="填写运单号，可选"
              />
              <div class="table-actions">
                <button
                  class="table-button table-button--accent"
                  :disabled="!statusDraft[order.id] || updatingId === order.id || !hasPermission('order:edit')"
                  @click="handleStatusUpdate(order)"
                >
                  {{ updatingId === order.id ? '处理中...' : '更新状态' }}
                </button>
                <RouterLink class="table-button" :to="`/orders/${order.id}`">查看详情</RouterLink>
              </div>
            </div>
          </div>
        </article>
      </div>

      <div class="pagination-row">
        <button class="table-button" :disabled="page <= 1" @click="changePage(page - 1)">上一页</button>
        <span>第 {{ page }} / {{ totalPages }} 页</span>
        <button class="table-button" :disabled="page >= totalPages" @click="changePage(page + 1)">下一页</button>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { RouterLink } from 'vue-router'

import PageHeader from '../components/PageHeader.vue'
import { bulkShipOrders, searchOrders, updateOrderStatus } from '../api/orders'
import { hasPermission } from '../stores/auth'
import { formatCurrency, formatOrderStatus } from '../utils/formatters'

const loading = ref(false)
const errorMessage = ref('')
const orders = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const totalPages = ref(1)
const updatingId = ref('')
const bulkShipping = ref(false)
const selectedOrderIds = ref([])
const bulkCarrier = ref('顺丰速运')
const statusDraft = reactive({})
const carrierDraft = reactive({})
const trackingDraft = reactive({})
const filters = reactive({
  keyword: '',
  status: '',
})

const tabs = [
  { value: '', label: '全部' },
  { value: 'PENDING_PAYMENT', label: '待付款' },
  { value: 'PROCESSING', label: '待出货' },
  { value: 'SHIPPED', label: '运输中' },
  { value: 'DELIVERED', label: '已完成' },
  { value: 'REFUNDING', label: '退货/退款/取消' },
]

const nextStatusMap = {
  PENDING_PAYMENT: [{ value: 'PROCESSING', label: '转为待出货' }, { value: 'CANCELLED', label: '取消订单' }],
  PROCESSING: [{ value: 'SHIPPED', label: '标记已发货' }, { value: 'REFUNDING', label: '转售后处理' }],
  SHIPPED: [{ value: 'DELIVERED', label: '标记已完成' }, { value: 'REFUNDING', label: '转售后处理' }],
  DELIVERED: [],
  CANCELLED: [],
  REFUNDING: [],
}

function availableStatusOptions(status) {
  return nextStatusMap[status] || []
}

function changeStatus(value) {
  filters.status = value
  page.value = 1
  loadOrders()
}

function changePage(nextPage) {
  page.value = nextPage
  loadOrders()
}

function applyFilters() {
  page.value = 1
  loadOrders()
}

function resetFilters() {
  filters.keyword = ''
  filters.status = ''
  page.value = 1
  loadOrders()
}

async function loadOrders() {
  loading.value = true
  errorMessage.value = ''
  try {
    const result = await searchOrders({
      page: page.value,
      pageSize: pageSize.value,
      keyword: filters.keyword,
      status: filters.status,
    })
    orders.value = result.data.items
    total.value = result.data.total
    totalPages.value = Math.max(1, Math.ceil(total.value / pageSize.value))
    selectedOrderIds.value = []
    orders.value.forEach((order) => {
      statusDraft[order.id] = ''
      carrierDraft[order.id] = order.logistics_info?.carrier || ''
      trackingDraft[order.id] = order.logistics_info?.tracking_no || ''
    })
  } catch (error) {
    errorMessage.value = error.message || '加载订单失败'
  } finally {
    loading.value = false
  }
}

async function handleStatusUpdate(order) {
  updatingId.value = order.id
  try {
    await updateOrderStatus(order.id, {
      target_status: statusDraft[order.id],
      carrier: carrierDraft[order.id],
      tracking_no: trackingDraft[order.id],
    })
    await loadOrders()
  } catch (error) {
    errorMessage.value = error.message || '更新订单状态失败'
  } finally {
    updatingId.value = ''
  }
}

async function handleBulkShip() {
  bulkShipping.value = true
  errorMessage.value = ''
  try {
    await bulkShipOrders({
      order_ids: selectedOrderIds.value,
      carrier: bulkCarrier.value || '默认物流',
      note: '后台批量发货',
    })
    await loadOrders()
  } catch (error) {
    errorMessage.value = error.message || '批量发货失败'
  } finally {
    bulkShipping.value = false
  }
}

onMounted(loadOrders)
</script>
