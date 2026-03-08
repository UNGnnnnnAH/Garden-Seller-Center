<template>
  <section class="page-section">
    <PageHeader eyebrow="商品" title="编辑商品" description="支持维护图片、SKU、动态属性，并可直接发布。" />
    <div v-if="loading" class="panel-card"><p class="muted">正在加载商品详情...</p></div>
    <ProductForm
      v-else
      :model="form"
      v-model:dynamicAttributesText="dynamicAttributesText"
      :medias="form.medias"
      :submitting="submitting"
      :publishing="publishing"
      :show-publish="true"
      submit-text="保存修改"
      @upload-files="handleUpload"
      @remove-media="removeMedia"
      @submit="handleSave"
      @publish="handlePublish"
    />
    <p v-if="successMessage" class="success-text">{{ successMessage }}</p>
    <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'

import ProductForm from '../components/ProductForm.vue'
import PageHeader from '../components/PageHeader.vue'
import { fetchProductDetail, publishProduct, updateProduct, uploadProductImages } from '../api/products'

const route = useRoute()
const loading = ref(true)
const submitting = ref(false)
const publishing = ref(false)
const successMessage = ref('')
const errorMessage = ref('')
const dynamicAttributesText = ref('{}')

const form = reactive({
  name: '',
  subtitle: '',
  product_kind: 'STANDARD',
  category: 'POT_ACCESSORY',
  brand: '',
  status: 'DRAFT',
  description: '',
  medias: [],
  skus: [],
})

async function loadDetail() {
  loading.value = true
  try {
    const result = await fetchProductDetail(route.params.id)
    Object.assign(form, result.data)
    dynamicAttributesText.value = JSON.stringify(result.data.dynamic_attributes || {}, null, 2)
  } catch (error) {
    errorMessage.value = error.message || '加载商品详情失败'
  } finally {
    loading.value = false
  }
}

async function handleUpload(files) {
  try {
    const result = await uploadProductImages(files)
    form.medias.push(...result.data.files)
  } catch (error) {
    errorMessage.value = error.message || '上传图片失败'
  }
}

function removeMedia(index) {
  form.medias.splice(index, 1)
}

async function handleSave() {
  submitting.value = true
  successMessage.value = ''
  errorMessage.value = ''
  try {
    await updateProduct(route.params.id, {
      ...form,
      dynamic_attributes: JSON.parse(dynamicAttributesText.value),
    })
    successMessage.value = '商品修改已保存'
  } catch (error) {
    errorMessage.value = error.message || '保存失败'
  } finally {
    submitting.value = false
  }
}

async function handlePublish() {
  publishing.value = true
  try {
    await handleSave()
    await publishProduct(route.params.id)
    form.status = 'ACTIVE'
    successMessage.value = '商品已保存并发布'
  } catch (error) {
    errorMessage.value = error.message || '发布失败'
  } finally {
    publishing.value = false
  }
}

onMounted(loadDetail)
</script>
