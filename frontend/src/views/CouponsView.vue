<template>
  <section class="page-section">
    <PageHeader eyebrow="营销中心" title="优惠券/折扣活动" description="支持创建、启用、停用和删除优惠券。"/>

    <form class="panel-card form-grid two-column" @submit.prevent="handleCreate">
      <label class="field"><span>优惠券名称</span><input v-model.trim="form.name" /></label>
      <label class="field">
        <span>类型</span>
        <select v-model="form.coupon_type">
          <option value="FULL_REDUCTION">满减券</option>
          <option value="DISCOUNT">折扣券</option>
        </select>
      </label>
      <label class="field"><span>优惠金额</span><input v-model.number="form.amount" type="number" step="0.01" /></label>
      <label class="field"><span>最低消费</span><input v-model.number="form.min_order_amount" type="number" step="0.01" /></label>
      <label class="field"><span>适用范围</span><input v-model.trim="form.applicable_scope" /></label>
      <label class="field">
        <span>是否启用</span>
        <select v-model="form.enabled">
          <option :value="true">启用</option>
          <option :value="false">停用</option>
        </select>
      </label>
      <label class="field"><span>开始时间</span><input v-model="form.valid_from" type="datetime-local" /></label>
      <label class="field"><span>结束时间</span><input v-model="form.valid_to" type="datetime-local" /></label>
      <div class="actions-row">
        <button class="primary-button" :disabled="submitting || !hasPermission('coupon:create')">{{ submitting ? '创建中...' : '创建优惠券' }}</button>
      </div>
    </form>

    <div class="table-card">
      <div class="toolbar">
        <p class="muted">共 {{ coupons.length }} 张优惠券</p>
        <button class="secondary-button" @click="loadCoupons">刷新列表</button>
      </div>
      <p v-if="loading" class="muted">正在加载优惠券数据...</p>
      <p v-else-if="errorMessage" class="error-text">{{ errorMessage }}</p>

      <table v-else class="data-table">
        <thead>
          <tr>
            <th>名称</th>
            <th>类型</th>
            <th>金额</th>
            <th>门槛</th>
            <th>范围</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="coupon in coupons" :key="coupon.id">
            <td>{{ coupon.name }}</td>
            <td>{{ coupon.coupon_type }}</td>
            <td>{{ formatCurrency(coupon.amount) }}</td>
            <td>{{ formatCurrency(coupon.min_order_amount) }}</td>
            <td>{{ coupon.applicable_scope }}</td>
            <td><span :class="['status-badge', coupon.enabled ? 'status-active' : 'status-inactive']">{{ coupon.enabled ? '启用中' : '已停用' }}</span></td>
            <td>
              <div class="table-actions">
                <button class="table-button table-button--accent" type="button" :disabled="updatingId === coupon.id || !hasPermission('coupon:edit')" @click="toggleCoupon(coupon)">
                  {{ updatingId === coupon.id ? '处理中...' : coupon.enabled ? '停用' : '启用' }}
                </button>
                <button class="table-button" type="button" :disabled="deletingId === coupon.id || !hasPermission('coupon:edit')" @click="handleDelete(coupon.id)">
                  {{ deletingId === coupon.id ? '删除中...' : '删除' }}
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { createCoupon, deleteCoupon, fetchCoupons, updateCoupon } from '../api/coupons'
import { hasPermission } from '../stores/auth'
import { formatCurrency } from '../utils/formatters'

const loading = ref(false)
const submitting = ref(false)
const updatingId = ref('')
const deletingId = ref('')
const errorMessage = ref('')
const coupons = ref([])
const form = reactive({
  name: '春季满减券',
  coupon_type: 'FULL_REDUCTION',
  amount: 20,
  min_order_amount: 99,
  applicable_scope: 'ALL_PRODUCTS',
  valid_from: '2026-03-08T09:00',
  valid_to: '2026-04-08T23:59',
  enabled: true,
})

async function loadCoupons() {
  loading.value = true
  errorMessage.value = ''
  try {
    const result = await fetchCoupons()
    coupons.value = result.data.items
  } catch (error) {
    errorMessage.value = error.message || '加载优惠券失败'
  } finally {
    loading.value = false
  }
}

async function handleCreate() {
  submitting.value = true
  errorMessage.value = ''
  try {
    await createCoupon({ ...form, valid_from: new Date(form.valid_from).toISOString(), valid_to: new Date(form.valid_to).toISOString() })
    await loadCoupons()
  } catch (error) {
    errorMessage.value = error.message || '创建优惠券失败'
  } finally {
    submitting.value = false
  }
}

async function toggleCoupon(coupon) {
  updatingId.value = coupon.id
  errorMessage.value = ''
  try {
    await updateCoupon(coupon.id, { enabled: !coupon.enabled })
    await loadCoupons()
  } catch (error) {
    errorMessage.value = error.message || '更新优惠券失败'
  } finally {
    updatingId.value = ''
  }
}

async function handleDelete(couponId) {
  deletingId.value = couponId
  errorMessage.value = ''
  try {
    await deleteCoupon(couponId)
    await loadCoupons()
  } catch (error) {
    errorMessage.value = error.message || '删除优惠券失败'
  } finally {
    deletingId.value = ''
  }
}

onMounted(loadCoupons)
</script>
