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
          </div>
        </div>
        
        <div class="profile-actions">
          <el-button type="primary" @click="$router.push('/recharge')">
            <el-icon><Wallet /></el-icon> 充值
          </el-button>
          <el-button @click="$router.push('/orders')">
            <el-icon><List /></el-icon> 账单明细
          </el-button>
        </div>
        
        <div class="profile-stats">
          <div class="stat-item clickable" @click="$router.push('/recharge')">
            <div class="stat-value">¥{{ userStore.user?.balance?.toFixed(2) || '0.00' }}</div>
            <div class="stat-label">账户余额</div>
          </div>
          <div class="stat-item clickable" @click="$router.push('/modules')">
            <div class="stat-value">{{ questionnaires.length }}</div>
            <div class="stat-label">我的方案</div>
          </div>
          <div class="stat-item clickable" @click="$router.push('/compare')">
            <div class="stat-value">{{ completedCount }}</div>
            <div class="stat-label">已完成</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import { questionnaireApi } from '../api'
import { Wallet, List } from '@element-plus/icons-vue'

const userStore = useUserStore()
const questionnaires = ref([])

const completedCount = computed(() => {
  return questionnaires.value.filter(q => q.status === 'completed').length
})

onMounted(async () => {
  try {
    const data = await questionnaireApi.getList()
    questionnaires.value = data
  } catch (error) {
    console.error('获取问卷列表失败:', error)
  }
})
</script>

<style scoped>
.profile-page {
  padding: 40px 20px;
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
  border-radius: 12px;
  padding: 32px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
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
}

.profile-info h2 {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px;
}

.profile-info p {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.profile-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
  padding-bottom: 24px;
  border-bottom: 1px solid #e4e7ed;
}

.profile-stats {
  display: flex;
  gap: 48px;
}

.stat-item {
  text-align: center;
  cursor: pointer;
  padding: 12px 24px;
  border-radius: 8px;
  transition: all 0.3s;
}

.stat-item:hover {
  background: #f5f7fa;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: #00a89e;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}
</style>
