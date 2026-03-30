<template>
  <div class="modules-page">
    <div class="container">
      <div class="page-header">
        <h1 class="page-title">功能模块</h1>
        <p class="page-description">
          选择您需要的功能模块，按品牌落地顺序依次完成，生成完整品牌方案
        </p>
      </div>
      
      <!-- 模块列表 -->
      <div class="modules-list">
        <div
          v-for="(module, index) in modules"
          :key="module.id"
          class="module-item"
          :class="{ 'disabled': !module.is_available }"
        >
          <div class="module-number">{{ index + 1 }}</div>
          <div class="module-content">
            <div class="module-info">
              <div class="module-header">
                <el-icon class="module-icon"><component :is="module.icon" /></el-icon>
                <h3 class="module-name">{{ module.name }}</h3>
                <el-tag v-if="!module.is_available" type="info" size="small">即将上线</el-tag>
              </div>
              <p class="module-desc">{{ module.description }}</p>
            </div>
            <div class="module-actions">
              <div class="module-cost">
                <span class="cost-label">费用</span>
                <span class="cost-value">¥{{ module.cost }}</span>
              </div>
              <el-button
                v-if="module.is_available"
                type="primary"
                @click="startModule(module.id)"
              >
                开始
              </el-button>
              <el-button v-else disabled>敬请期待</el-button>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 历史记录 -->
      <div v-if="questionnaires.length > 0" class="history-section">
        <h2 class="section-title">我的方案</h2>
        <el-table :data="questionnaires" style="width: 100%">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column label="模块" width="150">
            <template #default="{ row }">
              {{ getModuleName(row.module_type) }}
            </template>
          </el-table-column>
          <el-table-column label="状态" width="120">
            <template #default="{ row }">
              <el-tag :type="row.status === 'completed' ? 'success' : 'warning'">
                {{ row.status === 'completed' ? '已完成' : '进行中' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="创建时间">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200">
            <template #default="{ row }">
              <el-button
                v-if="row.status === 'completed'"
                link
                type="primary"
                @click="viewSolutions(row.id)"
              >
                查看方案
              </el-button>
              <el-button
                v-else
                link
                type="primary"
                @click="continueQuestionnaire(row.id, row.module_type)"
              >
                继续填写
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { moduleApi, questionnaireApi } from '../api'

const router = useRouter()
const modules = ref([])
const questionnaires = ref([])

onMounted(async () => {
  await Promise.all([fetchModules(), fetchQuestionnaires()])
})

const fetchModules = async () => {
  try {
    const data = await moduleApi.getList()
    modules.value = data
  } catch (error) {
    ElMessage.error('获取模块列表失败')
  }
}

const fetchQuestionnaires = async () => {
  try {
    const data = await questionnaireApi.getList()
    questionnaires.value = data
  } catch (error) {
    console.error('获取问卷列表失败:', error)
  }
}

const getModuleName = (moduleType) => {
  const module = modules.value.find(m => m.id === moduleType)
  return module?.name || moduleType
}

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleString('zh-CN')
}

const startModule = async (moduleId) => {
  try {
    const data = await questionnaireApi.create({ module_type: moduleId })
    router.push(`/questionnaire/${moduleId}?id=${data.id}`)
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '创建问卷失败')
  }
}

const continueQuestionnaire = (id, moduleType) => {
  router.push(`/questionnaire/${moduleType}?id=${id}`)
}

const viewSolutions = (id) => {
  router.push(`/solutions/${id}`)
}
</script>

<style scoped>
.modules-page {
  padding: 40px 20px;
}

.container {
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 48px;
}

.page-title {
  font-size: 32px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}

.page-description {
  font-size: 16px;
  color: #606266;
}

.modules-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 48px;
}

.module-item {
  display: flex;
  align-items: stretch;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  overflow: hidden;
  transition: all 0.3s;
}

.module-item:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.module-item.disabled {
  opacity: 0.7;
}

.module-number {
  width: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #00d4c8 0%, #00a89e 100%);
  color: white;
  font-size: 24px;
  font-weight: 600;
}

.module-content {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24px;
  gap: 24px;
}

.module-info {
  flex: 1;
}

.module-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.module-icon {
  font-size: 24px;
  color: #00a89e;
}

.module-name {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.module-desc {
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
}

.module-actions {
  display: flex;
  align-items: center;
  gap: 24px;
}

.module-cost {
  text-align: center;
}

.cost-label {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.cost-value {
  font-size: 20px;
  font-weight: 600;
  color: #f56c6c;
}

.history-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 20px;
}

@media (max-width: 768px) {
  .module-content {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .module-actions {
    width: 100%;
    justify-content: space-between;
  }
}
</style>
