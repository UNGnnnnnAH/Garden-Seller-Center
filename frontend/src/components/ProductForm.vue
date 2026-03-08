<template>
  <form class="panel-grid" @submit.prevent="$emit('submit')">
    <section class="panel-card">
      <h3>基础信息</h3>
      <div class="form-grid two-column">
        <label class="field">
          <span>商品名称</span>
          <input v-model.trim="model.name" placeholder="新手阳台种植套装" />
        </label>
        <label class="field">
          <span>副标题</span>
          <input v-model.trim="model.subtitle" placeholder="适合家庭园艺初学者" />
        </label>
        <label class="field">
          <span>商品类型</span>
          <select v-model="model.product_kind">
            <option value="STANDARD">普通商品</option>
            <option value="BUNDLE">组合商品</option>
          </select>
        </label>
        <label class="field">
          <span>商品分类</span>
          <select v-model="model.category">
            <option value="MECHANICAL_TOOL">机械工具</option>
            <option value="HAND_TOOL">手动工具</option>
            <option value="SEED">种子</option>
            <option value="LIVE_PLANT">活体植物</option>
            <option value="SOIL_FERTILIZER">营养土/肥料</option>
            <option value="POT_ACCESSORY">花盆/配件</option>
            <option value="BUNDLE">组合套装</option>
          </select>
        </label>
        <label class="field">
          <span>品牌</span>
          <input v-model.trim="model.brand" placeholder="GardenPro" />
        </label>
        <label class="field">
          <span>状态</span>
          <select v-model="model.status">
            <option value="DRAFT">草稿</option>
            <option value="ACTIVE">上架中</option>
            <option value="INACTIVE">已下架</option>
          </select>
        </label>
      </div>
      <label class="field">
        <span>商品描述</span>
        <textarea v-model.trim="model.description" rows="4" />
      </label>
    </section>

    <section class="panel-card">
      <div class="toolbar">
        <h3>商品图片</h3>
        <input type="file" multiple accept="image/*" @change="handleFiles" />
      </div>
      <div class="image-grid">
        <div v-for="(media, index) in medias" :key="media.url" class="image-card">
          <img :src="resolveAsset(media.url)" alt="" class="preview-image" />
          <button class="table-button" type="button" @click="$emit('remove-media', index)">删除</button>
        </div>
      </div>
    </section>

    <section class="panel-card">
      <h3>动态属性</h3>
      <textarea v-model="dynamicAttributesTextModel" rows="8" class="json-box"></textarea>
    </section>

    <section class="panel-card">
      <div class="toolbar">
        <h3>SKU 列表</h3>
        <button class="secondary-button" type="button" @click="addSku">新增 SKU</button>
      </div>
      <div v-for="(sku, index) in model.skus" :key="index" class="sku-card">
        <div class="form-grid two-column">
          <label class="field">
            <span>SKU 编码</span>
            <input v-model.trim="sku.sku_id" />
          </label>
          <label class="field">
            <span>SKU 名称</span>
            <input v-model.trim="sku.title" />
          </label>
          <label class="field">
            <span>售价</span>
            <input v-model.number="sku.price" type="number" step="0.01" />
          </label>
          <label class="field">
            <span>折扣价</span>
            <input v-model.number="sku.discount_price" type="number" step="0.01" />
          </label>
          <label class="field">
            <span>库存</span>
            <input v-model.number="sku.inventory.quantity" type="number" min="0" />
          </label>
          <label class="field">
            <span>安全库存</span>
            <input v-model.number="sku.inventory.safety_stock" type="number" min="0" />
          </label>
          <label class="field">
            <span>SKU 图片地址</span>
            <input v-model.trim="sku.image_url" placeholder="/static/uploads/products/..." />
          </label>
        </div>
        <div class="table-actions">
          <button v-if="model.skus.length > 1" class="table-button" type="button" @click="removeSku(index)">删除 SKU</button>
        </div>
      </div>
    </section>

    <div class="actions-row">
      <button class="primary-button" :disabled="submitting">{{ submitText }}</button>
      <button v-if="showPublish" class="secondary-button" type="button" :disabled="publishing" @click="$emit('publish')">
        {{ publishing ? '发布中...' : '保存并发布' }}
      </button>
    </div>
  </form>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  model: { type: Object, required: true },
  dynamicAttributesText: { type: String, required: true },
  medias: { type: Array, required: true },
  submitting: { type: Boolean, default: false },
  publishing: { type: Boolean, default: false },
  showPublish: { type: Boolean, default: false },
  submitText: { type: String, default: '保存' },
})

const emit = defineEmits(['update:dynamicAttributesText', 'upload-files', 'remove-media', 'submit', 'publish'])

const dynamicAttributesTextModel = computed({
  get: () => props.dynamicAttributesText,
  set: (value) => emit('update:dynamicAttributesText', value),
})

function handleFiles(event) {
  const files = Array.from(event.target.files || [])
  if (files.length) emit('upload-files', files)
  event.target.value = ''
}

function addSku() {
  props.model.skus.push({
    sku_id: '',
    title: '',
    barcode: null,
    price: 0,
    discount_price: null,
    cost_price: null,
    currency: 'CNY',
    attributes: {},
    inventory: { quantity: 0, safety_stock: 0, warehouse_code: 'DEFAULT' },
    pricing_meta: {},
    image_url: '',
  })
}

function removeSku(index) {
  props.model.skus.splice(index, 1)
}

function resolveAsset(path) {
  if (!path) return ''
  return path.startsWith('http') ? path : `http://127.0.0.1:8000${path}`
}
</script>
