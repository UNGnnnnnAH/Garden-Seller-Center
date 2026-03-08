<template>
  <section class="page-section">
    <PageHeader eyebrow="客户服务" title="评论管理" description="查看商品评论、区分待回复和已回复评论，并支持客服回复。"/>

    <div class="table-card">
      <table class="data-table">
        <thead>
          <tr>
            <th>买家</th>
            <th>商品</th>
            <th>评分</th>
            <th>评论内容</th>
            <th>状态</th>
            <th>回复</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="review in reviews" :key="review.id">
            <td>{{ review.customer_name }}</td>
            <td>{{ review.product_name }}</td>
            <td>{{ review.rating }} 星</td>
            <td>{{ review.content }}</td>
            <td>{{ formatReviewStatus(review.status) }}</td>
            <td>
              <div class="form-grid">
                <textarea v-model.trim="replyDrafts[review.id]" rows="2" :placeholder="review.reply || '输入回复内容'" />
                <button class="table-button table-button--accent" @click="saveReply(review)">保存回复</button>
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
import { fetchReviews, updateReview } from '../api/merchant'
import { formatReviewStatus } from '../utils/formatters'

const reviews = ref([])
const replyDrafts = reactive({})

async function loadReviews() {
  const result = await fetchReviews()
  reviews.value = result.data.items
  reviews.value.forEach((review) => {
    replyDrafts[review.id] = review.reply || ''
  })
}

async function saveReply(review) {
  await updateReview(review.id, {
    reply: replyDrafts[review.id],
    status: replyDrafts[review.id] ? 'REPLIED' : review.status,
  })
  await loadReviews()
}

onMounted(loadReviews)
</script>
