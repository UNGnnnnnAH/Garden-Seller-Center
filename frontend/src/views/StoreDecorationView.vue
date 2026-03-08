<template>
  <section class="page-section">
    <PageHeader eyebrow="店铺" title="店铺装修" description="管理店铺主视觉、首页文案、主题色和特色分区。" />

    <form class="panel-card form-grid two-column" @submit.prevent="save">
      <label class="field">
        <span>主题名称</span>
        <input v-model.trim="form.theme_name" />
      </label>
      <label class="field">
        <span>主色</span>
        <input v-model.trim="form.primary_color" />
      </label>
      <label class="field" style="grid-column: 1 / -1;">
        <span>主标题</span>
        <input v-model.trim="form.hero_title" />
      </label>
      <label class="field" style="grid-column: 1 / -1;">
        <span>副标题</span>
        <textarea v-model.trim="form.hero_subtitle" rows="3" />
      </label>
      <label class="field" style="grid-column: 1 / -1;">
        <span>特色分区</span>
        <input v-model.trim="sectionsText" placeholder="爆款种植套装, 春播专区, 工具保养指南" />
      </label>
      <div class="store-preview" :style="{ borderColor: form.primary_color }">
        <p class="eyebrow">店铺预览</p>
        <h3>{{ form.hero_title }}</h3>
        <p>{{ form.hero_subtitle }}</p>
        <div class="tag-list">
          <span v-for="section in form.featured_sections" :key="section" class="detail-tag detail-tag--light">{{ section }}</span>
        </div>
      </div>
      <div class="actions-row" style="grid-column: 1 / -1;">
        <button class="primary-button" :disabled="saving">{{ saving ? '保存中...' : '保存装修方案' }}</button>
      </div>
    </form>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { fetchStoreDecoration, updateStoreDecoration } from '../api/merchant'

const form = reactive({
  theme_name: '',
  hero_title: '',
  hero_subtitle: '',
  featured_sections: [],
  primary_color: '#2f6f4f',
})
const sectionsText = ref('')
const saving = ref(false)

async function loadDecoration() {
  const result = await fetchStoreDecoration()
  Object.assign(form, result.data)
  sectionsText.value = result.data.featured_sections.join(', ')
}

async function save() {
  saving.value = true
  try {
    form.featured_sections = sectionsText.value.split(',').map((item) => item.trim()).filter(Boolean)
    await updateStoreDecoration({ ...form })
  } finally {
    saving.value = false
  }
}

onMounted(loadDecoration)
</script>
