<template>
  <section class="page-section">
    <PageHeader eyebrow="商品" title="商品详情" description="查看商品基础信息、图片、动态属性和 SKU 明细。" />
    <div v-if="loading" class="panel-card"><p class="muted">正在加载商品详情...</p></div>
    <template v-else-if="product">
      <div class="feature-grid">
        <article class="panel-card">
          <h3>{{ product.name }}</h3>
          <p>{{ product.subtitle || '暂无副标题' }}</p>
          <p class="muted">{{ product.description || '暂无描述' }}</p>
        </article>
        <article class="panel-card">
          <h3>基础信息</h3>
          <p>品牌：{{ product.brand || '未设置' }}</p>
          <p>分类：{{ formatProductCategory(product.category) }}</p>
          <p>类型：{{ formatProductKind(product.product_kind) }}</p>
          <p>状态：{{ formatProductStatus(product.status) }}</p>
        </article>
        <article class="panel-card">
          <h3>动态属性</h3>
          <p v-for="(value, key) in product.dynamic_attributes" :key="key">{{ key }}：{{ value }}</p>
          <p v-if="!Object.keys(product.dynamic_attributes || {}).length" class="muted">暂无动态属性</p>
        </article>
      </div>

      <div class="panel-card">
        <div class="toolbar">
          <h3>商品图片</h3>
          <div class="table-actions">
            <button v-if="hasPermission('product:edit')" class="secondary-button" type="button" @click="moveMedia(-1)">左移</button>
            <button v-if="hasPermission('product:edit')" class="secondary-button" type="button" @click="moveMedia(1)">右移</button>
          </div>
        </div>
        <div class="image-grid">
          <div v-for="(media, index) in product.medias" :key="media.url" :class="['image-card', { 'image-card--active': index === selectedMediaIndex }]">
            <img :src="resolveAsset(media.url)" alt="" class="preview-image" @click="selectedMediaIndex = index" />
            <div class="table-actions">
              <button class="table-button" type="button" @click="selectedMediaIndex = index">选中</button>
              <button v-if="hasPermission('product:edit')" class="table-button" type="button" @click="removeMedia(media.url)">删除</button>
            </div>
          </div>
        </div>
      </div>

      <div class="table-card">
        <h3>SKU 明细</h3>
        <table class="data-table">
          <thead>
            <tr>
              <th>SKU</th>
              <th>图片</th>
              <th>售价</th>
              <th>折扣价</th>
              <th>库存</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="sku in product.skus" :key="sku.sku_id">
              <td>{{ sku.title }} / {{ sku.sku_id }}</td>
              <td><img v-if="sku.image_url" :src="resolveAsset(sku.image_url)" alt="" class="thumb-image" /></td>
              <td>{{ formatCurrency(sku.price) }}</td>
              <td>{{ sku.discount_price ? formatCurrency(sku.discount_price) : '-' }}</td>
              <td>{{ sku.inventory.quantity }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
    <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'

import PageHeader from '../components/PageHeader.vue'
import { deleteProductMedia, fetchProductDetail, reorderProductMedia } from '../api/products'
import { hasPermission } from '../stores/auth'
import { formatCurrency, formatProductCategory, formatProductKind, formatProductStatus } from '../utils/formatters'

const route = useRoute()
const loading = ref(true)
const errorMessage = ref('')
const product = ref(null)
const selectedMediaIndex = ref(0)

async function loadDetail() {
  loading.value = true
  try {
    const result = await fetchProductDetail(route.params.id)
    product.value = result.data
  } catch (error) {
    errorMessage.value = error.message || '加载商品详情失败'
  } finally {
    loading.value = false
  }
}

function resolveAsset(path) {
  return path?.startsWith('http') ? path : `http://127.0.0.1:8000${path}`
}

function moveMedia(direction) {
  if (!product.value?.medias?.length) return
  const targetIndex = selectedMediaIndex.value + direction
  if (targetIndex < 0 || targetIndex >= product.value.medias.length) return
  const medias = [...product.value.medias]
  ;[medias[selectedMediaIndex.value], medias[targetIndex]] = [medias[targetIndex], medias[selectedMediaIndex.value]]
  product.value.medias = medias
  selectedMediaIndex.value = targetIndex
  reorderProductMedia(route.params.id, medias.map((item) => item.url)).catch(() => {})
}

async function removeMedia(mediaUrl) {
  try {
    const result = await deleteProductMedia(route.params.id, mediaUrl)
    product.value = result.data
  } catch (error) {
    errorMessage.value = error.message || '删除商品图片失败'
  }
}

onMounted(loadDetail)
</script>
