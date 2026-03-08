<template>
  <article class="stat-card">
    <p class="stat-label">{{ label }}</p>
    <strong class="stat-value">{{ value }}</strong>
    <p class="stat-helper">{{ helper }}</p>
  </article>
</template>

<script setup>
defineProps({
  label: String,
  value: String,
  helper: String,
})
</script>
