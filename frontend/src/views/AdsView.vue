<template>
  <section class="page-section">
    <PageHeader eyebrow="营销中心" title="广告" description="创建和维护店铺广告活动，记录预算、渠道和投放目标。">
      <button class="primary-button" @click="showForm = !showForm">{{ showForm ? '收起新建' : '新建广告活动' }}</button>
    </PageHeader>

    <form v-if="showForm" class="panel-card form-grid two-column" @submit.prevent="submit">
      <label class="field">
        <span>活动名称</span>
        <input v-model.trim="form.name" />
      </label>
      <label class="field">
        <span>活动类型</span>
        <input v-model.trim="form.campaign_type" placeholder="站内广告 / 折扣活动" />
      </label>
      <label class="field">
        <span>投放渠道</span>
        <input v-model.trim="form.channel" />
      </label>
      <label class="field">
        <span>状态</span>
        <select v-model="form.status">
          <option value="ACTIVE">进行中</option>
          <option value="PLANNED">待开始</option>
          <option value="PAUSED">已暂停</option>
        </select>
      </label>
      <label class="field">
        <span>预算</span>
        <input v-model.number="form.budget" type="number" step="0.01" min="0" />
      </label>
      <label class="field">
        <span>ROI 目标</span>
        <input v-model.number="form.roi_target" type="number" step="0.1" min="0" />
      </label>
      <label class="field">
        <span>开始时间</span>
        <input v-model="form.start_at" type="datetime-local" />
      </label>
      <label class="field">
        <span>结束时间</span>
        <input v-model="form.end_at" type="datetime-local" />
      </label>
      <label class="field" style="grid-column: 1 / -1;">
        <span>备注</span>
        <textarea v-model.trim="form.note" rows="3" />
      </label>
      <div class="actions-row" style="grid-column: 1 / -1;">
        <button class="primary-button">保存活动</button>
      </div>
    </form>

    <div class="table-card">
      <table class="data-table">
        <thead>
          <tr>
            <th>活动</th>
            <th>渠道</th>
            <th>预算</th>
            <th>ROI</th>
            <th>状态</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="campaign in campaigns" :key="campaign.id">
            <td>
              <strong>{{ campaign.name }}</strong>
              <p class="table-subtitle">{{ campaign.campaign_type }}</p>
            </td>
            <td>{{ campaign.channel }}</td>
            <td>{{ formatCurrency(campaign.budget) }}</td>
            <td>{{ campaign.roi_target }}</td>
            <td>{{ formatCampaignStatus(campaign.status) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { createCampaign, fetchCampaigns } from '../api/merchant'
import { formatCampaignStatus, formatCurrency } from '../utils/formatters'

const showForm = ref(false)
const campaigns = ref([])
const form = reactive({
  name: '',
  campaign_type: '站内广告',
  status: 'ACTIVE',
  budget: 0,
  roi_target: 2.5,
  channel: '站内搜索',
  start_at: new Date().toISOString().slice(0, 16),
  end_at: new Date(Date.now() + 7 * 24 * 3600 * 1000).toISOString().slice(0, 16),
  note: '',
})

async function loadCampaigns() {
  const result = await fetchCampaigns()
  campaigns.value = result.data.items
}

async function submit() {
  await createCampaign({
    ...form,
    start_at: new Date(form.start_at).toISOString(),
    end_at: new Date(form.end_at).toISOString(),
  })
  showForm.value = false
  await loadCampaigns()
}

onMounted(loadCampaigns)
</script>
