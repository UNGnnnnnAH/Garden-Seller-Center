<template>
  <section class="page-section">
    <PageHeader
      eyebrow="Inventory"
      title="库存管理"
      description="真实后台通常会把低库存预警、仓库分布和补货建议放到一起，这里先做学习版工作台。"
    />

    <div class="feature-grid">
      <article class="feature-card">
        <h3>低库存预警</h3>
        <p>育苗托盘、泥炭土、番茄种子包已接近安全库存，建议优先补货。</p>
      </article>
      <article class="feature-card">
        <h3>仓库健康度</h3>
        <p>华东仓周转正常，华南仓活体植物类需优先冷链调拨。</p>
      </article>
      <article class="feature-card">
        <h3>库存策略</h3>
        <p>高频耗材按 14 天滚动补货，季节性商品按活动节奏提前备货。</p>
      </article>
    </div>

    <div class="table-card">
      <table class="data-table">
        <thead>
          <tr>
            <th>SKU</th>
            <th>商品名称</th>
            <th>仓库</th>
            <th>可售库存</th>
            <th>安全库存</th>
            <th>预警</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in inventoryRows" :key="item.sku">
            <td>{{ item.sku }}</td>
            <td>{{ item.name }}</td>
            <td>{{ item.warehouse }}</td>
            <td>{{ item.quantity }}</td>
            <td>{{ item.safetyStock }}</td>
            <td>
              <span :class="['status-badge', item.quantity <= item.safetyStock ? 'status-refunding' : 'status-completed']">
                {{ item.quantity <= item.safetyStock ? '需补货' : '健康' }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup>
import PageHeader from '../components/PageHeader.vue'

const inventoryRows = [
  { sku: 'SEED-001', name: '樱桃番茄种子', warehouse: '华东仓', quantity: 32, safetyStock: 40 },
  { sku: 'SOIL-002', name: '有机营养土 5L', warehouse: '华东仓', quantity: 180, safetyStock: 60 },
  { sku: 'TOOL-021', name: '不锈钢修枝剪', warehouse: '华南仓', quantity: 25, safetyStock: 20 },
  { sku: 'POT-007', name: '可降解育苗盆', warehouse: '华北仓', quantity: 16, safetyStock: 18 },
]
</script>
