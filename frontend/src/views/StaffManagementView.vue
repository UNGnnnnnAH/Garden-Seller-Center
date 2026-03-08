<template>
  <section class="page-section">
    <PageHeader eyebrow="设置" title="店员设置" description="维护店员账号、手机号、角色和启用状态。">
      <button class="primary-button" @click="showForm = !showForm">{{ showForm ? '收起新建' : '新增店员' }}</button>
    </PageHeader>

    <form v-if="showForm" class="panel-card form-grid two-column" @submit.prevent="submit">
      <label class="field">
        <span>用户名</span>
        <input v-model.trim="form.username" />
      </label>
      <label class="field">
        <span>显示名称</span>
        <input v-model.trim="form.display_name" />
      </label>
      <label class="field">
        <span>邮箱</span>
        <input v-model.trim="form.email" />
      </label>
      <label class="field">
        <span>电话</span>
        <input v-model.trim="form.phone" />
      </label>
      <label class="field" style="grid-column: 1 / -1;">
        <span>角色编码（逗号分隔）</span>
        <input v-model.trim="rolesText" placeholder="ops, catalog_manager" />
      </label>
      <div class="actions-row" style="grid-column: 1 / -1;">
        <button class="primary-button">保存店员</button>
      </div>
    </form>

    <div class="table-card">
      <table class="data-table">
        <thead>
          <tr>
            <th>用户名</th>
            <th>显示名称</th>
            <th>联系方式</th>
            <th>角色</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="member in members" :key="member.id">
            <td>{{ member.username }}</td>
            <td>{{ member.display_name }}</td>
            <td>{{ member.email }} / {{ member.phone }}</td>
            <td>{{ member.role_codes.join(', ') }}</td>
            <td>{{ member.enabled ? '启用中' : '已禁用' }}</td>
            <td>
              <button class="table-button" @click="toggleMember(member)">
                {{ member.enabled ? '禁用' : '启用' }}
              </button>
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
import { createStaffMember, fetchStaffMembers, updateStaffMember } from '../api/merchant'

const members = ref([])
const showForm = ref(false)
const rolesText = ref('')
const form = reactive({
  username: '',
  display_name: '',
  email: '',
  phone: '',
  role_codes: [],
  enabled: true,
})

async function loadMembers() {
  const result = await fetchStaffMembers()
  members.value = result.data.items
}

async function submit() {
  form.role_codes = rolesText.value.split(',').map((item) => item.trim()).filter(Boolean)
  await createStaffMember({ ...form })
  showForm.value = false
  rolesText.value = ''
  Object.assign(form, { username: '', display_name: '', email: '', phone: '', role_codes: [], enabled: true })
  await loadMembers()
}

async function toggleMember(member) {
  await updateStaffMember(member.id, { enabled: !member.enabled })
  await loadMembers()
}

onMounted(loadMembers)
</script>
