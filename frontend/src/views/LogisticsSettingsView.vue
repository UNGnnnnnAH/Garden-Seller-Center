<template>
  <section class="page-section">
    <PageHeader eyebrow="订单" title="物流设置" description="维护仓库联系人、默认物流渠道和免邮门槛等基础履约设置。" />

    <form class="panel-card form-grid two-column" @submit.prevent="save">
      <label class="field">
        <span>仓库名称</span>
        <input v-model.trim="form.warehouse_name" />
      </label>
      <label class="field">
        <span>默认物流</span>
        <input v-model.trim="form.default_carrier" />
      </label>
      <label class="field">
        <span>联系人</span>
        <input v-model.trim="form.contact_name" />
      </label>
      <label class="field">
        <span>联系电话</span>
        <input v-model.trim="form.contact_phone" />
      </label>
      <label class="field">
        <span>揽件时间窗</span>
        <input v-model.trim="form.pickup_window" />
      </label>
      <label class="field">
        <span>当日发货截止小时</span>
        <input v-model.number="form.same_day_cutoff_hour" type="number" min="0" max="23" />
      </label>
      <label class="field">
        <span>免邮门槛</span>
        <input v-model.number="form.free_shipping_threshold" type="number" step="0.01" min="0" />
      </label>
      <label class="field">
        <span>可用渠道</span>
        <input v-model.trim="channelsText" placeholder="顺丰速运, 中通快递, 京东物流" />
      </label>
      <label class="field" style="grid-column: 1 / -1;">
        <span>仓库地址</span>
        <textarea v-model.trim="form.address" rows="3" />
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
import { fetchLogisticsSettings, updateLogisticsSettings } from '../api/merchant'

const form = reactive({
  warehouse_name: '',
  contact_name: '',
  contact_phone: '',
  default_carrier: '',
  pickup_window: '',
  same_day_cutoff_hour: 16,
  free_shipping_threshold: 0,
  enabled_channels: [],
  address: '',
})

const channelsText = ref('')
const saving = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

async function loadSettings() {
  const result = await fetchLogisticsSettings()
  Object.assign(form, result.data)
  channelsText.value = result.data.enabled_channels.join(', ')
}

async function save() {
  saving.value = true
  errorMessage.value = ''
  successMessage.value = ''
  try {
    form.enabled_channels = channelsText.value.split(',').map((item) => item.trim()).filter(Boolean)
    const result = await updateLogisticsSettings({ ...form })
    Object.assign(form, result.data)
    successMessage.value = '物流设置已保存'
  } catch (error) {
    errorMessage.value = error.message || '保存失败'
  } finally {
    saving.value = false
  }
}

onMounted(loadSettings)
</script>
