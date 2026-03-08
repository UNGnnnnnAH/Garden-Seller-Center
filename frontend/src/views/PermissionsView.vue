<template>
  <section class="page-section">
    <PageHeader eyebrow="设置" title="权限中心" description="查看权限分组，并按角色勾选权限后保存。"/>

    <div class="service-layout">
      <aside class="table-card service-sidebar">
        <button
          v-for="role in roles"
          :key="role.code"
          :class="['service-thread', { 'service-thread--active': activeRoleCode === role.code }]"
          @click="selectRole(role.code)"
        >
          <strong>{{ formatRole(role.code) }}</strong>
          <p class="table-subtitle">{{ role.permissions.length }} 项权限</p>
        </button>
      </aside>

      <section class="panel-card" v-if="activeRoleCode">
        <div class="toolbar">
          <div>
            <strong>{{ formatRole(activeRoleCode) }}</strong>
            <p class="table-subtitle">按分组编辑权限，保存后重新登录即可看到菜单与按钮变化。</p>
          </div>
          <button class="primary-button" :disabled="saving" @click="savePermissions">
            {{ saving ? '保存中...' : '保存权限' }}
          </button>
        </div>

        <div class="feature-grid">
          <article v-for="group in groups" :key="group.group" class="panel-card">
            <h3>{{ groupTitle(group.group) }}</h3>
            <label v-for="permission in group.permissions" :key="permission.code" class="permission-row">
              <input v-model="selectedPermissions" type="checkbox" :value="permission.code" />
              <span>{{ permission.code }}</span>
            </label>
          </article>
        </div>
      </section>
    </div>

    <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>
    <p v-if="successMessage" class="success-text">{{ successMessage }}</p>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { fetchPermissionGroups, fetchRoles, updateRolePermissions } from '../api/rbac'
import { formatRole } from '../utils/formatters'

const groups = ref([])
const roles = ref([])
const activeRoleCode = ref('')
const selectedPermissions = ref([])
const saving = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const groupNameMap = {
  dashboard: '首页与概览',
  product: '商品中心',
  order: '订单中心',
  logistics: '物流设置',
  marketing: '营销中心',
  support: '客户服务',
  analytics: '商业分析',
  store: '店铺模块',
  settings: '系统设置',
  role: '角色权限',
  user: '用户管理',
  coupon: '优惠券',
  pricing: '智能调价',
}

function groupTitle(group) {
  return groupNameMap[group] || group
}

function selectRole(roleCode) {
  activeRoleCode.value = roleCode
  const role = roles.value.find((item) => item.code === roleCode)
  selectedPermissions.value = [...(role?.permissions || [])]
  successMessage.value = ''
}

async function loadData() {
  errorMessage.value = ''
  try {
    const [groupsResult, rolesResult] = await Promise.all([fetchPermissionGroups(), fetchRoles()])
    groups.value = groupsResult.data
    roles.value = rolesResult.data.items
    if (!activeRoleCode.value && roles.value.length) {
      selectRole(roles.value[0].code)
    }
  } catch (error) {
    errorMessage.value = error.message || '加载权限中心失败'
  }
}

async function savePermissions() {
  if (!activeRoleCode.value) return
  saving.value = true
  errorMessage.value = ''
  successMessage.value = ''
  try {
    await updateRolePermissions(activeRoleCode.value, selectedPermissions.value)
    successMessage.value = '角色权限已保存，重新登录后会应用新权限。'
    await loadData()
    selectRole(activeRoleCode.value)
  } catch (error) {
    errorMessage.value = error.message || '保存权限失败'
  } finally {
    saving.value = false
  }
}

onMounted(loadData)
</script>
