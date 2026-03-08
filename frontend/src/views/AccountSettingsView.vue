<template>
  <section class="page-section">
    <PageHeader eyebrow="设置" title="账号管理" description="维护商家账号通知方式、登录邮箱和安全开关。"/>

    <form class="panel-card form-grid two-column" @submit.prevent="save">
      <label class="field">
        <span>商家名称</span>
        <input v-model.trim="form.merchant_name" />
      </label>
      <label class="field">
        <span>登录邮箱</span>
        <input v-model.trim="form.login_email" />
      </label>
      <label class="field checkbox-field">
        <span>开启双重验证</span>
        <input v-model="form.two_factor_enabled" type="checkbox" />
      </label>
      <label class="field checkbox-field">
        <span>邮件通知</span>
        <input v-model="form.notify_by_email" type="checkbox" />
      </label>
      <label class="field checkbox-field">
        <span>短信通知</span>
        <input v-model="form.notify_by_sms" type="checkbox" />
      </label>
      <label class="field checkbox-field">
        <span>登录提醒</span>
        <input v-model="form.login_alert_enabled" type="checkbox" />
      </label>
      <div class="actions-row" style="grid-column: 1 / -1;">
        <button class="primary-button" :disabled="saving">{{ saving ? '保存中...' : '保存账号设置' }}</button>
      </div>
    </form>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { fetchAccountSettings, updateAccountSettings } from '../api/merchant'

const form = reactive({
  merchant_name: '',
  login_email: '',
  two_factor_enabled: false,
  notify_by_email: true,
  notify_by_sms: false,
  login_alert_enabled: true,
})
const saving = ref(false)

async function loadSettings() {
  const result = await fetchAccountSettings()
  Object.assign(form, result.data)
}

async function save() {
  saving.value = true
  try {
    await updateAccountSettings({ ...form })
  } finally {
    saving.value = false
  }
}

onMounted(loadSettings)
</script>
