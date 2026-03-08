<template>
  <section class="page-section">
    <PageHeader eyebrow="商品" title="添加商品" description="支持上传图片、多 SKU 录入和动态属性扩展。" />
    <ProductForm
      :model="form"
      v-model:dynamicAttributesText="dynamicAttributesText"
      :medias="form.medias"
      :submitting="submitting"
      submit-text="创建商品"
      @upload-files="handleUpload"
      @remove-media="removeMedia"
      @submit="handleCreate"
    />
    <p v-if="successMessage" class="success-text">{{ successMessage }}</p>
    <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'

import ProductForm from '../components/ProductForm.vue'
import PageHeader from '../components/PageHeader.vue'
import { createProduct, uploadProductImages } from '../api/products'

const submitting = ref(false)
const successMessage = ref('')
const errorMessage = ref('')

const form = reactive({
  name: '新手阳台种植套装',
  subtitle: '适合家庭园艺初学者',
  product_kind: 'STANDARD',
  category: 'POT_ACCESSORY',
  brand: 'GardenPro',
  status: 'ACTIVE',
  description: '包含花盆、营养土和种子，帮助新手快速体验家庭园艺。',
  medias: [],
  skus: [
    {
      sku_id: 'KIT-001',
      title: '标准版套装',
      barcode: null,
      price: 79.9,
      discount_price: 69.9,
      cost_price: null,
      currency: 'CNY',
      attributes: {},
      inventory: { quantity: 120, safety_stock: 20, warehouse_code: 'DEFAULT' },
      pricing_meta: {},
      image_url: '',
    },
  ],
})

const dynamicAttributesText = ref('{\n  "material": "eco-plastic",\n  "usage_scene": "balcony"\n}')

async function handleUpload(files) {
  try {
    const result = await uploadProductImages(files)
    form.medias.push(...result.data.files)
    if (result.data.files[0] && form.skus[0] && !form.skus[0].image_url) {
      form.skus[0].image_url = result.data.files[0].url
    }
  } catch (error) {
    errorMessage.value = error.message || '上传图片失败'
  }
}

function removeMedia(index) {
  form.medias.splice(index, 1)
}

async function handleCreate() {
  submitting.value = true
  errorMessage.value = ''
  successMessage.value = ''
  try {
    const result = await createProduct({
      ...form,
      tags: ['frontend-created', 'gardening'],
      dynamic_attributes: JSON.parse(dynamicAttributesText.value),
      bundle_items: [],
    })
    successMessage.value = `创建成功，商品编号：${result.data.id}`
  } catch (error) {
    errorMessage.value = error.message || '创建商品失败'
  } finally {
    submitting.value = false
  }
}
</script>
