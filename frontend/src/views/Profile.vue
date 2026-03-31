<template>
  <div class="profile-page">
    <div class="container">
      <h1 class="page-title">个人中心</h1>
      
      <div class="profile-card">
        <div class="profile-header">
          <div class="avatar">
            <el-icon :size="48"><User /></el-icon>
          </div>
          <div class="profile-info">
            <h2>{{ userStore.username }}</h2>
            <p>{{ userStore.user?.email || '未绑定邮箱' }}</p>
            <p class="join-time">加入于 {{ joinDate }}</p>
          </div>
        </div>
        
        <div class="profile-actions">
          <el-button type="primary" @click="$router.push('/recharge')">
            <el-icon><Wallet /></el-icon> 充值
          </el-button>
          <el-button @click="$router.push('/orders')">
            <el-icon><List /></el-icon> 账单明细
          </el-button>
          <el-button @click="$router.push('/history')">
            <el-icon><Clock /></el-icon> 历史记录
          </el-button>
        </div>
        
        <div class="profile-stats">
          <div class="stat-item clickable" @click="$router.push('/recharge')">
            <div class="stat-value">¥{{ userStore.user?.balance?.toFixed(2) || '0.00' }}</div>
            <div class="stat-label">账户余额</div>
          </div>
          <div class="stat-item clickable" @click="$router.push('/history')">
            <div class="stat-value">{{ totalCount }}</div>
            <div class="stat-label">我的问卷</div>
          </div>
          <div class="stat-item clickable" @click="$router.push('/history')">
            <div class="stat-value">{{ completedCount }}</div>
            <div class="stat-label">已完成</div>
          </div>
          <div class="stat-item clickable" @click="$router.push('/history?tab=solutions')">
            <div class="stat-value">{{ solutionsCount }}</div>
            <div class="stat-label">我的方案</div>
          </div>
        </div>
      </div>

      <!-- 快速操作卡片 -->
      <div class="quick-actions">
        <div class="action-card" @click="$router.push('/modules')">
          <div class="action-icon modules">
            <el-icon :size="28"><Grid /></el-icon>
          </div>
          <div class="action-info">
            <div class="action-title">功能模块</div>
            <div class="action-desc">使用10大AI营销模块</div>
          </div>
          <el-icon class="action-arrow"><ArrowRight /></el-icon>
        </div>
        <div class="action-card" @click="$router.push('/history')">
          <div class="action-icon history">
            <el-icon :size="28"><Clock /></el-icon>
          </div>
          <div class="action-info">
            <div class="action-title">历史记录</div>
            <div class="action-desc">查看问卷和方案历史</div>
          </div>
          <el-icon class="action-arrow"><ArrowRight /></el-icon>
        </div>
        <div class="action-card" @click="$router.push('/compare')">
          <div class="action-icon compare">
            <el-icon :size="28"><ScaleToOriginal /></el-icon>
          </div>
          <div class="action-info">
            <div class="action-title">方案对比</div>
            <div class="action-desc">横向对比多个方案</div>
          </div>
          <el-icon class="action-arrow"><ArrowRight /></el-icon>
        </div>
        <div class="action-card" @click="$router.push('/recharge')">
          <div class="action-icon recharge">
            <el-icon :size="28"><Wallet /></el-icon>
          </div>
          <div class="action-info">
            <div class="action-title">账户充值</div>
            <div class="action-desc">余额 ¥{{ userStore.user?.balance?.toFixed(2) || '0.00' }}</div>
          </div>
          <el-icon class="action-arrow"><ArrowRight /></el-icon>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import { questionnaireApi } from '../api'
import { User, Wallet, List, Clock, Grid, ArrowRight, ScaleToOriginal } from '@element-plus/icons-vue'

const userStore = useUserStore()
const totalCount = ref(0)
const completedCount = ref(0)
const solutionsCount = ref(0)

const joinDate = computed(() => {
  const user = userStore.user
  if (!user?.created_at) return '-'
  return new Date(user.created_at).toLocaleDateString('zh-CN')
})

onMounted(async () => {
  try {
    // 获取问卷统计
    const data = await questionnaireApi.getList({ page: 1, page_size: 1 })
    totalCount.value = data.total || 0
    // 完成的问卷
    const completedData = await questionnaireApi.getList({ page: 1, page_size: 1, status: 'completed' })
    completedCount.value = completedData.total || 0
    // 方案数
    const solutionsData = await questionnaireApi.getAllSolutions({ page: 1, page_size: 1 })
    solutionsCount.value = solutionsData.total || 0
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
  // 刷新用户余额
  await userStore.fetchProfile()
})
</script>

<style scoped>
.profile-page {
  padding: 40px 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.container {
  max-width: 800px;
  margin: 0 auto;
}

.page-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 24px;
}

.profile-card {
  background: white;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid #e4e7ed;
}

.avatar {
  width: 80px;
  height: 80px;
  background: linear-gradient(135deg, #00d4c8 0%, #00a89e 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
}

.profile-info h2 {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 6px;
}

.profile-info p {
  font-size: 14px;
  color: #909399;
  margin: 0 0 4px;
}

.join-time {
  font-size: 12px;
  color: #c0c4cc;
}

.profile-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
  padding-bottom: 24px;
  border-bottom: 1px solid #e4e7ed;
  flex-wrap: wrap;
}

.profile-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-item {
  text-align: center;
  cursor: pointer;
  padding: 16px 8px;
  border-radius: 10px;
  transition: all 0.3s;
  border: 1px solid transparent;
}

.stat-item:hover {
  background: #f0f9f8;
  border-color: #00d4c8;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #00a89e;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 13px;
  color: #909399;
}

/* 快速操作 */
.quick-actions {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.action-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  transition: all 0.3s;
}

.action-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
}

.action-icon {
  width: 52px;
  height: 52px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.action-icon.modules { background: #e8f4fd; color: #409eff; }
.action-icon.history { background: #fef3e2; color: #e6a23c; }
.action-icon.compare { background: #f0f9eb; color: #67c23a; }
.action-icon.recharge { background: #f0f9f8; color: #00a89e; }

.action-info {
  flex: 1;
}

.action-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.action-desc {
  font-size: 13px;
  color: #909399;
}

.action-arrow {
  color: #c0c4cc;
  font-size: 16px;
}

@media (max-width: 768px) {
  .profile-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .quick-actions {
    grid-template-columns: 1fr;
  }
}
</style>
