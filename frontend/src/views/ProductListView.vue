<template>
  <section class="page-section">
    <PageHeader eyebrow="商品" title="店铺商品" description="集中查看商品状态、封面、SKU 数量，并进入详情或编辑。">
      <div class="table-actions">
        <RouterLink class="secondary-button inline-link" to="/product-settings">商品设置</RouterLink>
        <RouterLink class="primary-button inline-link" to="/products/create">添加商品</RouterLink>
      </div>
    </PageHeader>

    <section class="filter-bar">
      <input v-model.trim="filters.keyword" placeholder="搜索商品名称、品牌或扩展属性" />
      <select v-model="filters.status">
        <option value="">全部状态</option>
        <option value="ACTIVE">上架中</option>
        <option value="DRAFT">草稿</option>
        <option value="INACTIVE">已下架</option>
      </select>
      <div></div>
      <button class="primary-button" type="button" @click="page = 1; loadProducts()">搜索</button>
      <button class="secondary-button" type="button" @click="resetFilters">重置</button>
    </section>

    <div class="table-card">
      <div class="toolbar">
        <strong>{{ total }} 个商品</strong>
        <p class="muted">支持查看详情、编辑、发布和查看动态属性。</p>
      </div>
      <p v-if="loading" class="muted">正在加载商品...</p>
      <p v-else-if="errorMessage" class="error-text">{{ errorMessage }}</p>
      <div v-else-if="!products.length" class="empty-state">
        <strong>当前没有符合条件的商品</strong>
        <p class="muted">可以调整筛选条件，或者直接去“添加商品”创建新品。</p>
      </div>
      <table v-else class="data-table">
        <thead>
          <tr>
            <th>商品</th>
            <th>分类</th>
            <th>状态</th>
            <th>SKU 数量</th>
            <th>动态属性</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in products" :key="item.id">
            <td>
              <div class="product-row">
                <img v-if="item.medias?.length" :src="resolveAsset(item.medias[0].url)" alt="" class="thumb-image" />
                <div>
                  <strong>{{ item.name }}</strong>
                  <p class="table-subtitle">{{ item.brand || '未设置品牌' }}</p>
                </div>
              </div>
            </td>
            <td>{{ formatProductCategory(item.category) }}</td>
            <td><span :class="['status-badge', `status-${item.status.toLowerCase()}`]">{{ formatProductStatus(item.status) }}</span></td>
            <td>{{ item.skus.length }}</td>
            <td>
              <button class="table-button" @click="expandedId = expandedId === item.id ? '' : item.id">
                {{ expandedId === item.id ? '收起' : '查看' }}
              </button>
              <div v-if="expandedId === item.id" class="inline-detail-card">
                <p v-for="(value, key) in item.dynamic_attributes" :key="key" class="detail-row">
                  <strong>{{ key }}</strong>：{{ value }}
                </p>
                <p v-if="!Object.keys(item.dynamic_attributes || {}).length" class="muted">暂无动态属性</p>
              </div>
            </td>
            <td>
              <div class="table-actions">
                <RouterLink class="table-button" :to="`/products/${item.id}`">详情</RouterLink>
                <RouterLink v-if="hasPermission('product:edit')" class="table-button" :to="`/products/${item.id}/edit`">编辑</RouterLink>
                <button
                  v-if="hasPermission('product:publish')"
                  class="table-button table-button--accent"
                  :disabled="publishingId === item.id"
                  @click="handlePublish(item.id)"
                >
                  {{ publishingId === item.id ? '发布中...' : '发布' }}
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>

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
import { publishProduct, searchProducts } from '../api/products'
import { hasPermission } from '../stores/auth'
import { formatProductCategory, formatProductStatus } from '../utils/formatters'

const loading = ref(false)
const errorMessage = ref('')
const products = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const totalPages = ref(1)
const publishingId = ref('')
const expandedId = ref('')
const filters = reactive({
  keyword: '',
  status: '',
})

function resolveAsset(path) {
  return path?.startsWith('http') ? path : `http://127.0.0.1:8000${path}`
}

function resetFilters() {
  filters.keyword = ''
  filters.status = ''
  page.value = 1
  loadProducts()
}

function changePage(nextPage) {
  page.value = nextPage
  loadProducts()
}

async function loadProducts() {
  loading.value = true
  errorMessage.value = ''
  try {
    const result = await searchProducts({ ...filters, page: page.value, pageSize: pageSize.value })
    products.value = result.data.items
    total.value = result.data.total
    totalPages.value = Math.max(1, Math.ceil(total.value / pageSize.value))
  } catch (error) {
    errorMessage.value = error.message || '加载商品失败'
  } finally {
    loading.value = false
  }
}

async function handlePublish(productId) {
  publishingId.value = productId
  try {
    await publishProduct(productId)
    await loadProducts()
  } catch (error) {
    errorMessage.value = error.message || '发布商品失败'
  } finally {
    publishingId.value = ''
  }
}

onMounted(loadProducts)
</script>
