<template>
  <section class="page-section">
    <PageHeader eyebrow="客户服务" title="聊天管理" description="查看买家聊天、AI 建议回复，并直接发送客服回复。"/>

    <div class="service-layout">
      <aside class="table-card service-sidebar">
        <button
          v-for="thread in threads"
          :key="thread.id"
          :class="['service-thread', { 'service-thread--active': activeId === thread.id }]"
          @click="activeId = thread.id"
        >
          <strong>{{ thread.customer_name }}</strong>
          <p class="table-subtitle">{{ thread.topic }}</p>
          <span class="status-badge status-draft">未读 {{ thread.unread_count }}</span>
        </button>
      </aside>
      <section class="panel-card" v-if="activeThread">
        <div class="toolbar">
          <div>
            <strong>{{ activeThread.customer_name }}</strong>
            <p class="table-subtitle">{{ activeThread.channel }} · {{ activeThread.topic }}</p>
          </div>
        </div>
        <div class="chat-panel">
          <div v-for="message in activeThread.messages" :key="message.sent_at + message.sender" :class="['chat-bubble', `chat-bubble--${message.sender}`]">
            <strong>{{ message.sender === 'customer' ? '买家' : '客服' }}</strong>
            <p>{{ message.content }}</p>
          </div>
        </div>
        <div class="inline-detail-card" v-if="activeThread.ai_suggested_reply">
          <strong>AI 建议回复</strong>
          <p class="detail-row">{{ activeThread.ai_suggested_reply }}</p>
        </div>
        <div class="form-grid" style="margin-top: 12px;">
          <textarea v-model.trim="replyText" rows="3" placeholder="输入客服回复内容..." />
          <div class="actions-row">
            <button class="primary-button" @click="sendReply">发送回复</button>
          </div>
        </div>
      </section>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

import PageHeader from '../components/PageHeader.vue'
import { fetchChatThreads, replyChatThread } from '../api/merchant'

const threads = ref([])
const activeId = ref('')
const replyText = ref('')

const activeThread = computed(() => threads.value.find((item) => item.id === activeId.value))

async function loadThreads() {
  const result = await fetchChatThreads()
  threads.value = result.data.items
  if (!activeId.value && threads.value.length) {
    activeId.value = threads.value[0].id
  }
}

async function sendReply() {
  if (!replyText.value || !activeId.value) return
  await replyChatThread(activeId.value, replyText.value)
  replyText.value = ''
  await loadThreads()
}

onMounted(loadThreads)
</script>
