<template>
  <div class="home">
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-content">
        <h1 class="hero-title">
          AI赋能品牌从0到1
          <span class="gradient-text">全流程落地</span>
        </h1>
        <p class="hero-subtitle">
          无需专业品牌团队，通过智能问答快速获取3版专业品牌方案<br>
          覆盖品牌定位、产品规划、营销策划等10大核心模块
        </p>
        <div class="hero-actions">
          <router-link v-if="!userStore.isLoggedIn" to="/register" class="btn-primary">
            免费开始
          </router-link>
          <router-link v-else to="/modules" class="btn-primary">
            开始创建品牌方案
          </router-link>
          <span class="hero-note">注册即送50元体验金</span>
        </div>
        
        <!-- 统计数据 -->
        <div class="stats">
          <div class="stat-item">
            <div class="stat-number">10+</div>
            <div class="stat-label">核心模块</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">3</div>
            <div class="stat-label">差异化方案</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">30秒</div>
            <div class="stat-label">方案生成</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 流程 Section -->
    <section class="section">
      <div class="container">
        <h2 class="section-title">三步完成品牌规划</h2>
        <div class="steps">
          <div class="step">
            <div class="step-number">1</div>
            <el-icon class="step-icon"><Edit /></el-icon>
            <h3 class="step-title">交互式问答</h3>
            <p class="step-desc">回答5-15个专业问题，系统自动分析品牌现状与需求</p>
          </div>
          <div class="step-arrow">
            <el-icon><ArrowRight /></el-icon>
          </div>
          <div class="step">
            <div class="step-number">2</div>
            <el-icon class="step-icon"><MagicStick /></el-icon>
            <h3 class="step-title">AI生成方案</h3>
            <p class="step-desc">DeepSeek AI 30秒生成3版差异化方案，专业可落地</p>
          </div>
          <div class="step-arrow">
            <el-icon><ArrowRight /></el-icon>
          </div>
          <div class="step">
            <div class="step-number">3</div>
            <el-icon class="step-icon"><DocumentChecked /></el-icon>
            <h3 class="step-title">对比导出</h3>
            <p class="step-desc">多维度对比方案，一键导出PDF/Word完整品牌方案</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 模块 Section -->
    <section class="section section-gray">
      <div class="container">
        <h2 class="section-title">10大核心模块，覆盖品牌全生命周期</h2>
        <div class="modules-grid">
          <div v-for="module in modules" :key="module.id" class="module-card">
            <div class="module-icon">
              <el-icon><component :is="module.icon" /></el-icon>
            </div>
            <h3 class="module-name">{{ module.name }}</h3>
            <p class="module-desc">{{ module.description }}</p>
            <div class="module-cost">¥{{ module.cost }}</div>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="section cta-section">
      <div class="container">
        <h2 class="cta-title">准备好开启您的品牌之旅了吗？</h2>
        <p class="cta-desc">立即注册，免费体验品牌定位模块</p>
        <router-link v-if="!userStore.isLoggedIn" to="/register" class="btn-primary btn-large">
          免费注册体验
        </router-link>
        <router-link v-else to="/modules" class="btn-primary btn-large">
          进入功能模块
        </router-link>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import { moduleApi } from '../api'

const userStore = useUserStore()
const modules = ref([])

onMounted(async () => {
  try {
    const data = await moduleApi.getList()
    modules.value = data
  } catch (error) {
    console.error('获取模块列表失败:', error)
  }
})
</script>

<style scoped>
.hero {
  background: linear-gradient(135deg, #00d4c8 0%, #00a89e 100%);
  padding: 100px 20px 80px;
  text-align: center;
  color: white;
}

.hero-content {
  max-width: 800px;
  margin: 0 auto;
}

.hero-title {
  font-size: 48px;
  font-weight: 700;
  margin-bottom: 24px;
  line-height: 1.2;
}

.gradient-text {
  background: linear-gradient(90deg, #ffd700, #ffed4e);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-subtitle {
  font-size: 20px;
  line-height: 1.8;
  margin-bottom: 40px;
  opacity: 0.95;
}

.hero-actions {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  margin-bottom: 60px;
}

.btn-primary {
  background: white;
  color: #00a89e;
  padding: 16px 48px;
  border-radius: 8px;
  font-size: 18px;
  font-weight: 600;
  text-decoration: none;
  display: inline-block;
  transition: all 0.3s;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
}

.btn-large {
  padding: 18px 56px;
  font-size: 20px;
}

.hero-note {
  font-size: 14px;
  opacity: 0.9;
}

.stats {
  display: flex;
  justify-content: center;
  gap: 80px;
}

.stat-item {
  text-align: center;
}

.stat-number {
  font-size: 36px;
  font-weight: 700;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 16px;
  opacity: 0.9;
}

.section {
  padding: 80px 20px;
}

.section-gray {
  background: #f5f7fa;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
}

.section-title {
  text-align: center;
  font-size: 32px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 48px;
}

.steps {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 40px;
}

.step {
  text-align: center;
  max-width: 280px;
  position: relative;
}

.step-number {
  position: absolute;
  top: -16px;
  left: 50%;
  transform: translateX(-50%);
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, #00d4c8 0%, #00a89e 100%);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 16px;
}

.step-icon {
  font-size: 48px;
  color: #00a89e;
  margin-bottom: 16px;
}

.step-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}

.step-desc {
  font-size: 15px;
  color: #606266;
  line-height: 1.6;
}

.step-arrow {
  color: #c0c4cc;
  font-size: 24px;
}

.modules-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 20px;
}

.module-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: all 0.3s;
}

.module-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.module-icon {
  width: 56px;
  height: 56px;
  background: linear-gradient(135deg, #00d4c8 0%, #00a89e 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
}

.module-icon .el-icon {
  font-size: 28px;
  color: white;
}

.module-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.module-desc {
  font-size: 13px;
  color: #909399;
  line-height: 1.5;
  margin-bottom: 12px;
}

.module-cost {
  font-size: 18px;
  font-weight: 600;
  color: #f56c6c;
}

.cta-section {
  background: linear-gradient(135deg, #00d4c8 0%, #00a89e 100%);
  text-align: center;
  color: white;
}

.cta-title {
  font-size: 36px;
  font-weight: 600;
  margin-bottom: 16px;
}

.cta-desc {
  font-size: 18px;
  opacity: 0.95;
  margin-bottom: 32px;
}

@media (max-width: 1024px) {
  .modules-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .hero-title {
    font-size: 32px;
  }
  
  .hero-subtitle {
    font-size: 16px;
  }
  
  .stats {
    flex-direction: column;
    gap: 24px;
  }
  
  .steps {
    flex-direction: column;
  }
  
  .step-arrow {
    transform: rotate(90deg);
  }
  
  .modules-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .section-title {
    font-size: 24px;
  }
}
</style>
