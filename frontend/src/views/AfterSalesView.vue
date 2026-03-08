<template>
  <section class="page-section">
    <PageHeader eyebrow="客户服务" title="AI 智能客服" description="提交复杂植物养护问题，当前会进入预留的 RAG 接口，便于后续接知识库和向量检索。"/>

    <form class="panel-card form-grid" @submit.prevent="handleSubmit">
      <label class="field">
        <span>客户 ID</span>
        <input v-model.trim="form.customer_id" placeholder="可选，例如 c_10001" />
      </label>
      <label class="field">
        <span>售后问题</span>
        <textarea
          v-model.trim="form.question"
          rows="6"
          placeholder="例如：我的番茄苗移盆后叶片发黄、土壤表面长白霉，应该如何处理？"
        />
      </label>
      <div class="actions-row">
        <button class="primary-button" :disabled="submitting">{{ submitting ? '提交中...' : '提交工单' }}</button>
      </div>
    </form>

    <article v-if="result" class="result-card">
      <h3>提交结果</h3>
      <p class="success-text">售后问题已提交，系统已进入 AI 分类队列。</p>
      <p class="detail-row"><strong>客户 ID：</strong>{{ result.customer_id || '未填写' }}</p>
      <p class="detail-row"><strong>处理状态：</strong>{{ result.status }}</p>
      <p class="detail-row"><strong>问题摘要：</strong>{{ result.question }}</p>
    </article>

    <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { submitAfterSalesCase } from '../api/products'

const submitting = ref(false)
const errorMessage = ref('')
const result = ref(null)
const form = reactive({
  customer_id: '',
  question: '我的番茄幼苗移盆后叶片发黄，最近浇水较频繁，应该怎样补救？',
})

async function handleSubmit() {
  submitting.value = true
  errorMessage.value = ''
  try {
    const response = await submitAfterSalesCase(form)
    result.value = response.data
  } catch (error) {
    errorMessage.value = error.message || '提交售后问题失败'
  } finally {
    submitting.value = false
  }
}
</script>
