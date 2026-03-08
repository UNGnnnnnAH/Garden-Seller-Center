<template>
  <section class="page-section">
    <PageHeader
      eyebrow="Agentic"
      title="智能调价"
      description="模拟外部 Agent 提交竞品分析结果，然后更新指定 SKU 的折扣价。"
    />

    <form class="panel-card form-grid two-column" @submit.prevent="handleSubmit">
      <label class="field">
        <span>商品 ID</span>
        <input v-model.trim="form.product_id" placeholder="请输入 Mongo 商品 ID" />
      </label>

      <label class="field">
        <span>SKU 编码</span>
        <input v-model.trim="form.sku_id" placeholder="KIT-001" />
      </label>

      <label class="field">
        <span>竞品名称</span>
        <input v-model.trim="form.competitor_name" placeholder="Competitor Store" />
      </label>

      <label class="field">
        <span>竞品价格</span>
        <input v-model.number="form.competitor_price" type="number" step="0.01" min="0.01" />
      </label>

      <label class="field">
        <span>可信度</span>
        <input v-model.number="form.confidence_score" type="number" step="0.01" min="0" max="1" />
      </label>

      <label class="field">
        <span>最低折扣系数</span>
        <input v-model.number="form.floor_discount_rate" type="number" step="0.01" min="0.1" max="1" />
      </label>

      <div class="actions-row">
        <button class="primary-button" :disabled="submitting">
          {{ submitting ? '提交中...' : '执行智能调价' }}
        </button>
      </div>
    </form>

    <article v-if="result" class="result-card">
      <h3>调价结果</h3>
      <pre>{{ JSON.stringify(result, null, 2) }}</pre>
    </article>

    <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { smartPricing } from '../api/products'

const submitting = ref(false)
const errorMessage = ref('')
const result = ref(null)
const form = reactive({
  product_id: '',
  sku_id: 'KIT-001',
  competitor_name: 'GreenMart',
  competitor_price: 68.8,
  confidence_score: 0.83,
  floor_discount_rate: 0.85,
})

async function handleSubmit() {
  submitting.value = true
  errorMessage.value = ''

  try {
    const response = await smartPricing({
      product_id: form.product_id,
      sku_id: form.sku_id,
      competitor: {
        competitor_name: form.competitor_name,
        competitor_price: form.competitor_price,
        confidence_score: form.confidence_score,
        note: 'submitted from vue admin console',
      },
      floor_discount_rate: form.floor_discount_rate,
    })
    result.value = response.data
  } catch (error) {
    errorMessage.value = error.message || '智能调价失败。'
  } finally {
    submitting.value = false
  }
}
</script>
