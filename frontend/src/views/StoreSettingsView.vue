<template>
  <section class="page-section">
    <PageHeader eyebrow="店铺" title="店铺设置" description="维护店铺基础资料、客服联系方式和首页公告。" />

    <form class="panel-card form-grid two-column" @submit.prevent="save">
      <label class="field">
        <span>店铺名称</span>
        <input v-model.trim="form.store_name" />
      </label>
      <label class="field">
        <span>区域</span>
        <input v-model.trim="form.region" />
      </label>
      <label class="field">
        <span>行业</span>
        <input v-model.trim="form.industry" />
      </label>
      <label class="field">
        <span>联系邮箱</span>
        <input v-model.trim="form.contact_email" />
      </label>
      <label class="field">
        <span>客服电话</span>
        <input v-model.trim="form.support_phone" />
      </label>
      <label class="field" style="grid-column: 1 / -1;">
        <span>店铺公告</span>
        <textarea v-model.trim="form.announcement" rows="4" />
      </label>
      <div class="actions-row" style="grid-column: 1 / -1;">
        <button class="primary-button" :disabled="saving">{{ saving ? '保存中...' : '保存店铺设置' }}</button>
      </div>
    </form>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { fetchStoreSettings, updateStoreSettings } from '../api/merchant'

const form = reactive({
  store_name: '',
  region: '',
  industry: '',
  contact_email: '',
  support_phone: '',
  announcement: '',
})
const saving = ref(false)

async function loadSettings() {
  const result = await fetchStoreSettings()
  Object.assign(form, result.data)
}

async function save() {
  saving.value = true
  try {
    await updateStoreSettings({ ...form })
  } finally {
    saving.value = false
  }
}

onMounted(loadSettings)
</script>
