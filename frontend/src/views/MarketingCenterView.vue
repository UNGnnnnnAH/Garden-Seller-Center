<template>
  <section class="page-section">
    <PageHeader eyebrow="营销中心" title="营销中心" description="集中查看营销预算、广告活动和优惠券投放情况。">
      <div class="table-actions">
        <RouterLink class="table-button" to="/ads">广告</RouterLink>
        <RouterLink class="table-button" to="/coupons">优惠券/折扣活动</RouterLink>
      </div>
    </PageHeader>

    <div class="stats-grid compact-grid">
      <StatCard label="进行中活动" :value="String(overview.active_campaigns)" helper="当前营销中心正在执行的活动数量" />
      <StatCard label="营销预算" :value="formatCurrency(overview.total_budget)" helper="活动预算总额" />
      <StatCard label="平均 ROI 目标" :value="String(overview.avg_roi_target)" helper="用于评估投放质量" />
      <StatCard label="可用优惠券" :value="String(overview.enabled_coupon_count)" helper="已启用的优惠券数量" />
    </div>

    <div class="table-card">
      <div class="toolbar">
        <strong>活动概览</strong>
        <button class="secondary-button" @click="loadData">刷新</button>
      </div>
      <table class="data-table">
        <thead>
          <tr>
            <th>活动名称</th>
            <th>类型</th>
            <th>渠道</th>
            <th>预算</th>
            <th>状态</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="campaign in campaigns" :key="campaign.id">
            <td>{{ campaign.name }}</td>
            <td>{{ campaign.campaign_type }}</td>
            <td>{{ campaign.channel }}</td>
            <td>{{ formatCurrency(campaign.budget) }}</td>
            <td><span class="status-badge status-active">{{ formatCampaignStatus(campaign.status) }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { RouterLink } from 'vue-router'

import PageHeader from '../components/PageHeader.vue'
import StatCard from '../components/StatCard.vue'
import { fetchCampaigns, fetchMarketingOverview } from '../api/merchant'
import { formatCampaignStatus, formatCurrency } from '../utils/formatters'

const overview = reactive({
  active_campaigns: 0,
  total_budget: 0,
  avg_roi_target: 0,
  coupon_count: 0,
  enabled_coupon_count: 0,
})
const campaigns = ref([])

async function loadData() {
  const [overviewResult, campaignResult] = await Promise.all([fetchMarketingOverview(), fetchCampaigns()])
  Object.assign(overview, overviewResult.data)
  campaigns.value = campaignResult.data.items
}

onMounted(loadData)
</script>
