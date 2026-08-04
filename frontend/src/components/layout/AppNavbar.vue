<script setup lang="ts">
import { useRouter, useRoute } from "vue-router";

const router = useRouter();
const route = useRoute();

const navItems = [
  { path: "/", label: "首页" },
  { path: "/upload", label: "知识库" },
  { path: "/qa", label: "AI 问答" },
];
</script>

<template>
  <nav class="navbar">
    <div class="navbar-brand" @click="router.push('/')">
      📚 AI Research Assistant
    </div>
    <div class="navbar-links">
      <button
        v-for="item in navItems"
        :key="item.path"
        :class="['nav-link', { active: route.path === item.path }]"
        @click="router.push(item.path)"
      >
        {{ item.label }}
      </button>
    </div>
  </nav>
</template>

<style scoped>
.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 60px;
  background: white;
  border-bottom: 1px solid #eee;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.navbar-brand {
  font-size: 1.1rem;
  font-weight: 700;
  cursor: pointer;
  user-select: none;
}

.navbar-links {
  display: flex;
  gap: 4px;
}

.nav-link {
  padding: 8px 16px;
  border: none;
  background: transparent;
  color: #666;
  font-size: 0.95rem;
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.2s;
}

.nav-link:hover {
  background: #f0f0f0;
  color: #333;
}

.nav-link.active {
  background: #f0e6ff;
  color: #667eea;
  font-weight: 600;
}
</style>
