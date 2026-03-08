<template>
  <section class="page-section">
    <PageHeader eyebrow="商品" title="商品设置" description="维护低库存提醒、组合商品开关、默认退货窗口等店铺级商品规则。" />

    <form class="panel-card form-grid two-column" @submit.prevent="save">
      <label class="field checkbox-field">
        <span>审核后自动上架</span>
        <input v-model="form.auto_publish_after_approval" type="checkbox" />
      </label>
      <label class="field checkbox-field">
        <span>允许组合商品</span>
        <input v-model="form.allow_bundle_sale" type="checkbox" />
      </label>
      <label class="field checkbox-field">
        <span>启用低库存提醒</span>
        <input v-model="form.show_low_stock_warning" type="checkbox" />
      </label>
      <label class="field">
        <span>低库存阈值</span>
        <input v-model.number="form.low_stock_threshold" type="number" min="0" />
      </label>
      <label class="field">
        <span>默认退货窗口（天）</span>
        <input v-model.number="form.default_return_window_days" type="number" min="0" />
      </label>
      <label class="field" style="grid-column: 1 / -1;">
        <span>默认售后说明</span>
        <textarea v-model.trim="form.default_warranty_note" rows="4" />
      </label>
      <div class="actions-row" style="grid-column: 1 / -1;">
        <button class="primary-button" :disabled="saving">{{ saving ? '保存中...' : '保存设置' }}</button>
        <p class="success-text" v-if="successMessage">{{ successMessage }}</p>
        <p class="error-text" v-if="errorMessage">{{ errorMessage }}</p>
      </div>
    </form>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { fetchProductSettings, updateProductSettings } from '../api/merchant'

const form = reactive({
  auto_publish_after_approval: false,
  allow_bundle_sale: true,
  show_low_stock_warning: true,
  low_stock_threshold: 10,
  default_return_window_days: 7,
  default_warranty_note: '',
})
const saving = ref(false)
const successMessage = ref('')
const errorMessage = ref('')

async function loadSettings() {
  const result = await fetchProductSettings()
  Object.assign(form, result.data)
}

async function save() {
  saving.value = true
  successMessage.value = ''
  errorMessage.value = ''
  try {
    await updateProductSettings({ ...form })
    successMessage.value = '商品设置已保存'
  } catch (error) {
    errorMessage.value = error.message || '保存失败'
  } finally {
    saving.value = false
  }
}

onMounted(loadSettings)
</script>
