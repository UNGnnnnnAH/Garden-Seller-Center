<template>
  <header class="page-header">
    <div>
      <p class="eyebrow">{{ eyebrow }}</p>
      <h2>{{ title }}</h2>
      <p class="muted">{{ description }}</p>
    </div>
    <slot />
  </header>
</template>

<script setup>
defineProps({
  eyebrow: {
    type: String,
    default: 'Admin',
  },
  title: {
    type: String,
    required: true,
  },
  description: {
    type: String,
    default: '',
  },
})
</script>
