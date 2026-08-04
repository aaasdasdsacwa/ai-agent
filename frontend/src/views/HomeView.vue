<script setup lang="ts">
import { useRouter } from "vue-router";

const router = useRouter();
</script>

<template>
  <div class="home">
    <div class="hero">
      <h1>AI Research Assistant</h1>
      <p class="subtitle">
        基于 RAG 与 Agent 的智能论文研究助手
      </p>
      <p class="description">
        上传论文 PDF，构建知识库，用 AI 进行智能问答与分析
      </p>
      <div class="actions">
        <button class="btn-primary" @click="router.push('/upload')">
          上传论文
        </button>
        <button class="btn-secondary" @click="router.push('/qa')">
          AI 问答
        </button>
      </div>
    </div>

    <div class="features">
      <div class="feature-card">
        <div class="feature-icon">📄</div>
        <h3>文档知识库</h3>
        <p>上传 PDF 论文，自动解析文本、保留页码与元数据，构建可检索的知识库</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon">🔍</div>
        <h3>RAG 智能问答</h3>
        <p>基于检索增强生成，从论文中精准查找答案，每条回答标注引用来源</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon">🤖</div>
        <h3>即将推出更多</h3>
        <p>论文分析 · 多论文对比 · Agent 研究助手 · RAG 效果评估</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.home {
  max-width: 960px;
  margin: 0 auto;
  padding: 40px 20px;
}

.hero {
  text-align: center;
  padding: 60px 0;
}

.hero h1 {
  font-size: 2.5rem;
  margin-bottom: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.subtitle {
  font-size: 1.2rem;
  color: #666;
  margin-bottom: 8px;
}

.description {
  color: #888;
  margin-bottom: 32px;
}

.actions {
  display: flex;
  gap: 16px;
  justify-content: center;
}

.btn-primary {
  padding: 12px 32px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: transform 0.2s;
}

.btn-primary:hover {
  transform: translateY(-2px);
}

.btn-secondary {
  padding: 12px 32px;
  background: white;
  color: #667eea;
  border: 2px solid #667eea;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: transform 0.2s;
}

.btn-secondary:hover {
  transform: translateY(-2px);
}

.features {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  margin-top: 40px;
}

.feature-card {
  padding: 32px 24px;
  border-radius: 12px;
  background: #f8f9fa;
  text-align: center;
  transition: box-shadow 0.2s;
}

.feature-card:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.feature-icon {
  font-size: 2.5rem;
  margin-bottom: 16px;
}

.feature-card h3 {
  margin-bottom: 8px;
  font-size: 1.1rem;
}

.feature-card p {
  color: #888;
  font-size: 0.9rem;
  line-height: 1.6;
}
</style>
