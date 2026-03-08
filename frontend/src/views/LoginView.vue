<template>
  <section class="login-page">
    <div class="login-card">
      <p class="eyebrow">Seller Login</p>
      <h2>园艺电商商家后台</h2>
      <p class="muted">
        这是部署前的完整演示版后台。登录后可以体验订单、商品、营销中心、客户服务、数据分析和店铺设置等模块。
      </p>

      <form class="form-grid" @submit.prevent="handleLogin">
        <label class="field">
          <span>用户名</span>
          <input v-model.trim="form.username" placeholder="admin" />
        </label>

        <label class="field">
          <span>密码</span>
          <input v-model.trim="form.password" type="password" placeholder="admin123" />
        </label>

        <button class="primary-button" :disabled="submitting">
          {{ submitting ? '登录中...' : '登录' }}
        </button>
      </form>

      <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>

      <div class="demo-box">
        <p><strong>演示账号：</strong></p>
        <p>`admin / admin123`</p>
        <p>`ops / ops123456`</p>
        <p>`service_chen / service123`</p>
      </div>
    </div>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { login } from '../api/auth'
import { setAuthSession } from '../stores/auth'

const router = useRouter()
const submitting = ref(false)
const errorMessage = ref('')
const form = reactive({
  username: 'admin',
  password: 'admin123',
})

async function handleLogin() {
  submitting.value = true
  errorMessage.value = ''

  try {
    const result = await login(form)
    setAuthSession(result.data)
    router.push('/')
  } catch (error) {
    errorMessage.value = error.message || '登录失败，请检查账号密码。'
  } finally {
    submitting.value = false
  }
}
</script>
