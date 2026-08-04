<script setup lang="ts">
defineProps<{
  message: string;
  retry?: () => void;
}>();
</script>

<template>
  <div class="error-alert">
    <span class="error-icon">⚠️</span>
    <span class="error-message">{{ message }}</span>
    <button v-if="retry" class="error-retry" @click="retry">重试</button>
  </div>
</template>

<style scoped>
.error-alert {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: #fff2f0;
  border: 1px solid #ffccc7;
  border-radius: 8px;
  margin: 16px 0;
}

.error-icon {
  font-size: 1.1rem;
}

.error-message {
  flex: 1;
  color: #cf1322;
  font-size: 0.9rem;
}

.error-retry {
  padding: 4px 12px;
  background: white;
  border: 1px solid #ff7875;
  color: #cf1322;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
}

.error-retry:hover {
  background: #fff1f0;
}
</style>
