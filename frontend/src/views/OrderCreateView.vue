<template>
  <section class="page-section">
    <PageHeader eyebrow="订单" title="创建订单" description="从后台录入订单，并在后端执行库存扣减。" />
    <form class="panel-card form-grid" @submit.prevent="handleCreate">
      <div class="form-grid two-column">
        <label class="field"><span>客户编号</span><input v-model.trim="form.customer_id" /></label>
        <label class="field"><span>客户姓名</span><input v-model.trim="form.customer_name" /></label>
        <label class="field"><span>渠道</span><input v-model.trim="form.channel" /></label>
        <label class="field"><span>支付方式</span><input v-model.trim="form.payment_method" /></label>
      </div>
      <label class="field"><span>备注</span><textarea v-model.trim="form.note" rows="3" /></label>

      <section class="panel-card">
        <h3>收货信息</h3>
        <div class="form-grid two-column">
          <label class="field"><span>收货人</span><input v-model.trim="form.shipping_address.receiver_name" /></label>
          <label class="field"><span>手机号</span><input v-model.trim="form.shipping_address.phone" /></label>
          <label class="field"><span>省份</span><input v-model.trim="form.shipping_address.province" /></label>
          <label class="field"><span>城市</span><input v-model.trim="form.shipping_address.city" /></label>
          <label class="field"><span>区县</span><input v-model.trim="form.shipping_address.district" /></label>
          <label class="field"><span>详细地址</span><input v-model.trim="form.shipping_address.detail" /></label>
        </div>
      </section>

      <section class="panel-card">
        <div class="toolbar">
          <h3>商品项</h3>
          <button class="secondary-button" type="button" @click="addItem">新增商品项</button>
        </div>
        <div v-for="(item, index) in form.items" :key="index" class="sku-card">
          <div class="form-grid two-column">
            <label class="field"><span>商品 ID</span><input v-model.trim="item.product_id" /></label>
            <label class="field"><span>SKU 编码</span><input v-model.trim="item.sku_id" /></label>
            <label class="field"><span>数量</span><input v-model.number="item.quantity" type="number" min="1" /></label>
          </div>
        </div>
      </section>

      <div class="actions-row">
        <button class="primary-button" :disabled="submitting">{{ submitting ? '创建中...' : '创建订单' }}</button>
      </div>
    </form>
    <p v-if="successMessage" class="success-text">{{ successMessage }}</p>
    <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { createOrder } from '../api/orders'

const submitting = ref(false)
const successMessage = ref('')
const errorMessage = ref('')
const form = reactive({
  customer_id: 'c_manual_001',
  customer_name: '后台录单用户',
  channel: 'Admin',
  payment_method: '后台支付',
  note: '',
  shipping_address: {
    receiver_name: '后台录单用户',
    phone: '13800001111',
    province: '上海市',
    city: '上海市',
    district: '浦东新区',
    detail: '世纪大道 1 号',
  },
  items: [{ product_id: '', sku_id: '', quantity: 1 }],
})

function addItem() {
  form.items.push({ product_id: '', sku_id: '', quantity: 1 })
}

async function handleCreate() {
  submitting.value = true
  successMessage.value = ''
  errorMessage.value = ''
  try {
    const result = await createOrder(form)
    successMessage.value = `订单创建成功，订单号：${result.data.order_no}`
  } catch (error) {
    errorMessage.value = error.message || '创建订单失败'
  } finally {
    submitting.value = false
  }
}
</script>
