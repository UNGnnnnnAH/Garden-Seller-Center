<template>
  <section class="page-section">
    <PageHeader eyebrow="系统权限" title="用户管理" description="支持新增用户、编辑用户资料、禁用用户，以及分配角色。" />

    <form class="panel-card form-grid two-column" @submit.prevent="handleCreateUser">
      <label class="field"><span>用户名</span><input v-model.trim="createForm.username" /></label>
      <label class="field"><span>姓名</span><input v-model.trim="createForm.full_name" /></label>
      <label class="field"><span>手机号</span><input v-model.trim="createForm.phone" /></label>
      <label class="field"><span>来源</span><input v-model.trim="createForm.source" /></label>
      <label class="field">
        <span>状态</span>
        <select v-model="createForm.status"><option value="ACTIVE">启用</option><option value="INACTIVE">停用</option></select>
      </label>
      <label class="field">
        <span>初始角色</span>
        <select v-model="createForm.roles" multiple class="role-select">
          <option v-for="role in roles" :key="role.code" :value="role.code">{{ formatRole(role.code) }}</option>
        </select>
      </label>
      <div class="actions-row">
        <button class="primary-button" :disabled="creating || !hasPermission('user:assign_role')">{{ creating ? '创建中...' : '新增用户' }}</button>
      </div>
    </form>

    <div class="table-card">
      <div class="toolbar">
        <p class="muted">共 {{ total }} 个系统用户</p>
        <button class="secondary-button" @click="loadData">刷新数据</button>
      </div>

      <p v-if="loading" class="muted">正在加载用户数据...</p>
      <p v-else-if="errorMessage" class="error-text">{{ errorMessage }}</p>

      <table v-else class="data-table">
        <thead>
          <tr>
            <th>用户名</th>
            <th>姓名</th>
            <th>手机号</th>
            <th>来源</th>
            <th>状态</th>
            <th>角色分配</th>
            <th>管理动作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.username }}</td>
            <td><input v-model.trim="userDraft[user.id].full_name" class="inline-input" /></td>
            <td><input v-model.trim="userDraft[user.id].phone" class="inline-input" /></td>
            <td>{{ user.source }}</td>
            <td>
              <span :class="['status-badge', user.status === 'ACTIVE' ? 'status-active' : 'status-inactive']">
                {{ user.status === 'ACTIVE' ? '启用中' : '已停用' }}
              </span>
            </td>
            <td>
              <select v-model="roleDraft[user.id]" multiple class="role-select">
                <option v-for="role in roles" :key="role.code" :value="role.code">{{ formatRole(role.code) }}</option>
              </select>
            </td>
            <td>
              <div class="table-actions">
                <button class="table-button table-button--accent" type="button" :disabled="savingId === user.id || !hasPermission('user:assign_role')" @click="handleSave(user.id)">
                  {{ savingId === user.id ? '保存中...' : '保存' }}
                </button>
                <button class="table-button" type="button" :disabled="disablingId === user.id || !hasPermission('user:assign_role')" @click="toggleUserStatus(user)">
                  {{ disablingId === user.id ? '处理中...' : user.status === 'ACTIVE' ? '禁用' : '启用' }}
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
import { reactive, ref } from 'vue'
import { onMounted } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { fetchUsers, createUser, updateUser } from '../api/users'
import { assignUserRoles, fetchRoles } from '../api/rbac'
import { hasPermission } from '../stores/auth'
import { formatRole } from '../utils/formatters'

const loading = ref(false)
const errorMessage = ref('')
const assigningId = ref('')
const savingId = ref('')
const disablingId = ref('')
const creating = ref(false)
const users = ref([])
const roles = ref([])
const total = ref(0)
const roleDraft = reactive({})
const userDraft = reactive({})
const createForm = reactive({
  username: '',
  full_name: '',
  phone: '',
  roles: [],
  source: '后台创建',
  status: 'ACTIVE',
})

async function loadData() {
  loading.value = true
  errorMessage.value = ''
  try {
    const [usersResult, rolesResult] = await Promise.all([fetchUsers(), fetchRoles()])
    users.value = usersResult.data.items
    total.value = usersResult.data.total
    roles.value = rolesResult.data.items
    for (const user of users.value) {
      roleDraft[user.id] = [...user.roles]
      userDraft[user.id] = { full_name: user.full_name, phone: user.phone || '' }
    }
  } catch (error) {
    errorMessage.value = error.message || '加载用户或角色失败。'
  } finally {
    loading.value = false
  }
}

async function handleCreateUser() {
  creating.value = true
  errorMessage.value = ''
  try {
    await createUser(createForm)
    createForm.username = ''
    createForm.full_name = ''
    createForm.phone = ''
    createForm.roles = []
    await loadData()
  } catch (error) {
    errorMessage.value = error.message || '新增用户失败。'
  } finally {
    creating.value = false
  }
}

async function handleSave(userId) {
  savingId.value = userId
  errorMessage.value = ''
  try {
    await updateUser(userId, userDraft[userId])
    await assignUserRoles(userId, roleDraft[userId] || [])
    await loadData()
  } catch (error) {
    errorMessage.value = error.message || '保存用户信息失败。'
  } finally {
    savingId.value = ''
  }
}

async function toggleUserStatus(user) {
  disablingId.value = user.id
  errorMessage.value = ''
  try {
    await updateUser(user.id, { status: user.status === 'ACTIVE' ? 'INACTIVE' : 'ACTIVE' })
    await loadData()
  } catch (error) {
    errorMessage.value = error.message || '切换用户状态失败。'
  } finally {
    disablingId.value = ''
  }
}

onMounted(loadData)
</script>
