<template>
  <div class="app-shell">
    <aside v-if="isAuthenticated" :class="['sidebar', { 'sidebar--collapsed': sidebarCollapsed }]">
      <div class="brand-panel">
        <div class="brand-mark">G</div>
        <div v-if="!sidebarCollapsed">
          <p class="eyebrow">Garden Seller Center</p>
          <h1>绿野商家后台</h1>
          <p class="muted">面向园艺工具与耗材电商的商家工作台</p>
        </div>
      </div>

      <div v-for="section in menuSections" :key="section.key" class="nav-section">
        <button class="section-toggle" type="button" @click="toggleSection(section.key)">
          <span>{{ section.label }}</span>
          <span>{{ openSections[section.key] ? '▾' : '▸' }}</span>
        </button>
        <nav v-if="openSections[section.key]" class="nav-menu">
          <RouterLink
            v-for="item in section.items.filter((entry) => !entry.permission || hasPermission(entry.permission))"
            :key="item.to"
            :to="item.to"
          >
            {{ item.label }}
          </RouterLink>
        </nav>
      </div>

      <div class="sidebar-footer">
        <div class="user-card">
          <div class="user-avatar">{{ authState.username.slice(0, 1).toUpperCase() }}</div>
          <div v-if="!sidebarCollapsed">
            <strong>{{ authState.username }}</strong>
            <p class="muted">商家后台账号</p>
          </div>
        </div>
        <button v-if="!sidebarCollapsed" class="ghost-button" @click="showRolePanel = !showRolePanel">
          {{ showRolePanel ? '收起权限' : '查看权限' }}
        </button>
        <div v-if="showRolePanel && !sidebarCollapsed" class="detail-panel">
          <p class="detail-title">当前角色</p>
          <div class="tag-list">
            <span v-for="role in authState.roles" :key="role" class="detail-tag">{{ formatRole(role) }}</span>
          </div>
        </div>
        <button class="ghost-button" @click="logout">{{ sidebarCollapsed ? '退出' : '退出登录' }}</button>
      </div>
    </aside>

    <main :class="['main-panel', { 'main-panel--full': !isAuthenticated }]">
      <header v-if="isAuthenticated" class="topbar">
        <div>
          <p class="eyebrow">Seller Workspace</p>
          <h2>像真实卖家中心一样组织模块与流程</h2>
        </div>
        <div class="topbar-actions">
          <button class="secondary-button" @click="sidebarCollapsed = !sidebarCollapsed">
            {{ sidebarCollapsed ? '展开菜单' : '折叠菜单' }}
          </button>
          <div class="signal-pill">订单可操作</div>
          <div class="signal-pill">商品多 SKU</div>
          <div class="signal-pill">营销与客服</div>
        </div>
      </header>
      <RouterView />
    </main>
  </div>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { RouterLink, RouterView, useRouter } from 'vue-router'

import { authState, clearAuthSession, hasPermission } from './stores/auth'
import { formatRole } from './utils/formatters'

const router = useRouter()
const isAuthenticated = computed(() => Boolean(authState.token))
const sidebarCollapsed = ref(false)
const showRolePanel = ref(false)

const menuSections = [
  {
    key: 'home',
    label: '首页',
    items: [{ to: '/', label: '工作台', permission: 'dashboard:view' }],
  },
  {
    key: 'orders',
    label: '订单',
    items: [
      { to: '/orders', label: '我的订单', permission: 'order:view' },
      { to: '/returns', label: '退货/退款/取消', permission: 'order:view' },
      { to: '/logistics', label: '物流设置', permission: 'logistics:view' },
    ],
  },
  {
    key: 'products',
    label: '商品',
    items: [
      { to: '/products', label: '店铺商品', permission: 'product:view' },
      { to: '/products/create', label: '添加商品', permission: 'product:create' },
      { to: '/product-settings', label: '商品设置', permission: 'product:view' },
    ],
  },
  {
    key: 'marketing',
    label: '营销中心',
    items: [
      { to: '/marketing', label: '营销中心', permission: 'marketing:view' },
      { to: '/ads', label: '广告', permission: 'marketing:view' },
      { to: '/coupons', label: '优惠券/折扣活动', permission: 'coupon:view' },
    ],
  },
  {
    key: 'support',
    label: '客户服务',
    items: [
      { to: '/chat', label: '聊天管理', permission: 'support:view' },
      { to: '/after-sales', label: 'AI 智能客服', permission: 'order:view' },
      { to: '/reviews', label: '评论管理', permission: 'support:view' },
    ],
  },
  {
    key: 'data',
    label: '数据',
    items: [{ to: '/analytics', label: '商业分析', permission: 'analytics:view' }],
  },
  {
    key: 'store',
    label: '店铺',
    items: [
      { to: '/store-settings', label: '店铺设置', permission: 'store:view' },
      { to: '/store-decoration', label: '店铺装修', permission: 'store:view' },
    ],
  },
  {
    key: 'settings',
    label: '设置',
    items: [
      { to: '/staff', label: '店员设置', permission: 'settings:view' },
      { to: '/account-settings', label: '账号管理', permission: 'settings:view' },
      { to: '/permissions', label: '权限中心', permission: 'role:view' },
    ],
  },
]

const openSections = reactive(
  Object.fromEntries(menuSections.map((section) => [section.key, true])),
)

function toggleSection(key) {
  openSections[key] = !openSections[key]
}

function logout() {
  clearAuthSession()
  router.push('/login')
}
</script>
