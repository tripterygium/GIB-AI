<template>
  <div class="solutions-page">
    <div class="container">
      <!-- 头部 -->
      <div class="page-header">
        <div class="header-left">
          <el-button link @click="$router.push('/modules')">
            <el-icon><ArrowLeft /></el-icon> 返回模块
          </el-button>
          <div>
            <h1 class="page-title">{{ moduleTitle }}</h1>
            <p class="page-subtitle">基于您的回答，AI生成了3版差异化方案</p>
          </div>
        </div>
        <div class="header-actions">
          <el-button @click="showCompare = true">
            <el-icon><ScaleToOriginal /></el-icon> 方案对比
          </el-button>
          <el-button type="primary" @click="exportAll">
            <el-icon><Download /></el-icon> 导出全部
          </el-button>
        </div>
      </div>
      
      <!-- 方案列表 -->
      <div class="solutions-grid">
        <div
          v-for="solution in solutions"
          :key="solution.id"
          class="solution-card"
          :class="`type-${solution.solution_type}`"
        >
          <!-- 卡片头部 -->
          <div class="card-header">
            <div class="solution-type">
              <el-tag :type="getTypeTag(solution.solution_type)" size="large">
                {{ getTypeLabel(solution.solution_type) }}
              </el-tag>
            </div>
            <div class="solution-actions">
              <el-button
                link
                :type="solution.is_favorite ? 'warning' : ''"
                @click="toggleFavorite(solution)"
              >
                <el-icon><Star :filled="solution.is_favorite" /></el-icon>
              </el-button>
            </div>
          </div>
          
          <!-- 方案标题 -->
          <h2 class="solution-title">{{ solution.title }}</h2>
          
          <!-- 评分维度 -->
          <div class="solution-scores">
            <div class="score-item">
              <span class="score-label">落地难度</span>
              <el-rate
                :model-value="solution.difficulty_score / 2"
                :max="5"
                disabled
                show-score
                text-color="#ff9900"
              />
            </div>
            <div class="score-item">
              <span class="score-label">成本投入</span>
              <el-rate
                :model-value="solution.cost_score / 2"
                :max="5"
                disabled
                show-score
                text-color="#ff9900"
              />
            </div>
            <div class="score-item">
              <span class="score-label">预期效果</span>
              <el-rate
                :model-value="solution.effect_score / 2"
                :max="5"
                disabled
                show-score
                text-color="#ff9900"
              />
            </div>
            <div class="score-item">
              <span class="score-label">落地周期</span>
              <el-rate
                :model-value="solution.cycle_score / 2"
                :max="5"
                disabled
                show-score
                text-color="#ff9900"
              />
            </div>
          </div>
          
          <!-- 方案内容预览 -->
          <div class="solution-preview" v-html="renderMarkdown(solution.content.slice(0, 300) + '...')">
          </div>
          
          <!-- 操作按钮 -->
          <div class="card-actions">
            <el-button type="primary" @click="viewDetail(solution)">
              查看完整方案
            </el-button>
            <el-button @click="copySolution(solution)">
              <el-icon><DocumentCopy /></el-icon> 复制
            </el-button>
            <el-button @click="exportSolutionPdf(solution)">
              <el-icon><Download /></el-icon> PDF
            </el-button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 方案对比弹窗 -->
    <el-dialog
      v-model="showCompare"
      title="方案对比"
      width="90%"
      :fullscreen="isMobile"
    >
      <div class="compare-container">
        <el-table :data="compareData" style="width: 100%">
          <el-table-column prop="dimension" label="对比维度" width="120" fixed />
          <el-table-column
            v-for="solution in solutions"
            :key="solution.id"
            :label="getTypeLabel(solution.solution_type)"
          >
            <template #default="{ row }">
              <template v-if="row.type === 'score'">
                <el-rate
                  :model-value="row[solution.id] / 2"
                  :max="5"
                  disabled
                  show-score
                />
              </template>
              <template v-else>
                <div class="compare-text">{{ row[solution.id] }}</div>
              </template>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>
    
    <!-- 方案详情弹窗 -->
    <el-dialog
      v-model="showDetail"
      title="方案详情"
      width="80%"
      :fullscreen="isMobile"
    >
      <div v-if="selectedSolution" class="detail-content">
        <div class="detail-header">
          <el-tag :type="getTypeTag(selectedSolution.solution_type)" size="large">
            {{ getTypeLabel(selectedSolution.solution_type) }}
          </el-tag>
          <h2>{{ selectedSolution.title }}</h2>
        </div>
        <div class="detail-body" v-html="renderMarkdown(selectedSolution.content)">
        </div>
      </div>
      <template #footer>
        <el-button @click="showDetail = false">关闭</el-button>
        <el-button @click="copySolution(selectedSolution)">
          <el-icon><DocumentCopy /></el-icon> 复制内容
        </el-button>
        <el-button type="primary" @click="exportSolutionPdf(selectedSolution)">
          <el-icon><Download /></el-icon> 导出 PDF
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { marked } from 'marked'
import { ArrowLeft, ScaleToOriginal, Download, Star, DocumentCopy } from '@element-plus/icons-vue'
import { questionnaireApi, moduleApi } from '../api'

const route = useRoute()
const questionnaireId = route.params.questionnaireId

const solutions = ref([])
const showCompare = ref(false)
const showDetail = ref(false)
const selectedSolution = ref(null)
const isMobile = ref(window.innerWidth < 768)
const moduleTitle = ref('AI方案')

const MODULE_NAMES = {
  idea_validation: 'Idea验证方案',
  brand_positioning: '品牌定位方案',
  product_planning: '产品规划方案',
  pricing_strategy: '定价策略方案',
  value_chain: '价值链规划方案',
  channel_layout: '渠道布局方案',
  marketing_plan: '营销策划方案',
  content_marketing: '内容营销方案',
  launch_plan: '上市落地方案',
  operation_iteration: '运营迭代方案',
}

onMounted(async () => {
  await fetchSolutions()
  window.addEventListener('resize', () => {
    isMobile.value = window.innerWidth < 768
  })
})

const fetchSolutions = async () => {
  try {
    // 获取问卷信息，得到模块类型
    const questionnaire = await questionnaireApi.getDetail(questionnaireId)
    moduleTitle.value = MODULE_NAMES[questionnaire.module_type] || 'AI方案'

    const data = await questionnaireApi.getSolutions(questionnaireId)
    solutions.value = data
  } catch (error) {
    ElMessage.error('获取方案失败')
  }
}

const getTypeLabel = (type) => {
  const labels = {
    conservative: '保守型',
    innovative: '创新型',
    cost_optimized: '成本优化型'
  }
  return labels[type] || type
}

const getTypeTag = (type) => {
  const tags = {
    conservative: 'success',
    innovative: 'danger',
    cost_optimized: 'warning'
  }
  return tags[type] || 'info'
}

const renderMarkdown = (content) => {
  if (!content) return ''
  return marked(content)
}

const viewDetail = (solution) => {
  selectedSolution.value = solution
  showDetail.value = true
}

const copySolution = async (solution) => {
  try {
    await navigator.clipboard.writeText(solution.content)
    ElMessage.success('已复制到剪贴板')
  } catch (error) {
    ElMessage.error('复制失败')
  }
}

const toggleFavorite = async (solution) => {
  try {
    await questionnaireApi.toggleFavorite(solution.id)
    solution.is_favorite = !solution.is_favorite
    ElMessage.success(solution.is_favorite ? '已收藏' : '已取消收藏')
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const exportSolutionPdf = (solution) => {
  if (!solution) return
  const token = localStorage.getItem('token')
  const url = questionnaireApi.exportSolution(solution.id)
  window.open(`${url}?token=${token}`, '_blank')
}

const exportAll = () => {
  let content = `# ${moduleTitle.value}\n\n`
  solutions.value.forEach(solution => {
    content += `## ${getTypeLabel(solution.solution_type)}：${solution.title}\n\n`
    content += solution.content + '\n\n---\n\n'
  })
  
  const blob = new Blob([content], { type: 'text/markdown' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${moduleTitle.value}.md`
  a.click()
  URL.revokeObjectURL(url)
  
  ElMessage.success('导出成功')
}

const compareData = computed(() => {
  if (solutions.value.length === 0) return []
  
  return [
    {
      dimension: '落地难度',
      type: 'score',
      ...solutions.value.reduce((acc, s) => ({ ...acc, [s.id]: s.difficulty_score }), {})
    },
    {
      dimension: '成本投入',
      type: 'score',
      ...solutions.value.reduce((acc, s) => ({ ...acc, [s.id]: s.cost_score }), {})
    },
    {
      dimension: '预期效果',
      type: 'score',
      ...solutions.value.reduce((acc, s) => ({ ...acc, [s.id]: s.effect_score }), {})
    },
    {
      dimension: '落地周期',
      type: 'score',
      ...solutions.value.reduce((acc, s) => ({ ...acc, [s.id]: s.cycle_score }), {})
    },
    {
      dimension: '方案概述',
      type: 'text',
      ...solutions.value.reduce((acc, s) => ({ ...acc, [s.id]: s.title }), {})
    }
  ]
})
</script>

<style scoped>
.solutions-page {
  padding: 24px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 32px;
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 4px;
}

.page-subtitle {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.solutions-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}

.solution-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  display: flex;
  flex-direction: column;
  border-top: 4px solid;
}

.solution-card.type-conservative {
  border-top-color: #67c23a;
}

.solution-card.type-innovative {
  border-top-color: #f56c6c;
}

.solution-card.type-cost_optimized {
  border-top-color: #e6a23c;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.solution-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 16px;
  line-height: 1.4;
}

.solution-scores {
  margin-bottom: 16px;
}

.score-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.score-label {
  font-size: 13px;
  color: #606266;
}

.solution-preview {
  flex: 1;
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
  margin-bottom: 16px;
  overflow: hidden;
}

.solution-preview :deep(h2) {
  font-size: 16px;
  margin: 12px 0 8px;
}

.solution-preview :deep(p) {
  margin: 8px 0;
}

.card-actions {
  display: flex;
  gap: 12px;
}

.compare-container {
  overflow-x: auto;
}

.compare-text {
  font-size: 14px;
  line-height: 1.5;
}

.detail-content {
  max-height: 60vh;
  overflow-y: auto;
}

.detail-header {
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e4e7ed;
}

.detail-header h2 {
  margin: 12px 0 0;
  font-size: 22px;
}

.detail-body {
  font-size: 15px;
  line-height: 1.8;
}

.detail-body :deep(h2) {
  font-size: 20px;
  color: #303133;
  margin: 24px 0 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e4e7ed;
}

.detail-body :deep(h3) {
  font-size: 17px;
  color: #303133;
  margin: 16px 0 8px;
}

.detail-body :deep(p) {
  margin: 12px 0;
  color: #606266;
}

.detail-body :deep(ul, ol) {
  margin: 12px 0;
  padding-left: 24px;
}

.detail-body :deep(li) {
  margin: 6px 0;
}

@media (max-width: 1024px) {
  .solutions-grid {
    grid-template-columns: 1fr;
  }
  
  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }
}
</style>
