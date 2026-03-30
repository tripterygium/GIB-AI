<template>
  <div class="compare-page">
    <div class="container">
      <div class="page-header">
        <h1 class="page-title">方案对比中心</h1>
        <p class="page-description">查看所有模块的历史方案，选择方案进行横向对比分析</p>
      </div>

      <!-- 历史方案列表 -->
      <div class="questionnaires-section">
        <el-table
          :data="questionnaires"
          v-loading="loading"
          style="width: 100%"
          row-class-name="table-row"
        >
          <el-table-column label="模块" width="150">
            <template #default="{ row }">
              <div class="module-cell">
                <el-tag :type="getModuleTagType(row.module_type)" size="small">
                  {{ MODULE_NAMES[row.module_type] || row.module_type }}
                </el-tag>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="row.status === 'completed' ? 'success' : 'warning'" size="small">
                {{ row.status === 'completed' ? '已生成方案' : '进行中' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="创建时间" width="180">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作">
            <template #default="{ row }">
              <el-button
                v-if="row.status === 'completed'"
                type="primary"
                link
                @click="viewSolutions(row)"
              >
                查看方案
              </el-button>
              <el-button
                v-if="row.status === 'completed'"
                type="success"
                link
                @click="selectForCompare(row)"
                :disabled="selectedRows.length >= 2 && !isSelected(row)"
              >
                {{ isSelected(row) ? '取消选择' : '加入对比' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-empty v-if="!loading && questionnaires.length === 0" description="暂无历史方案，去完成模块问答后再来对比吧" />
      </div>

      <!-- 选中方案对比区域 -->
      <div v-if="selectedRows.length > 0" class="compare-section">
        <div class="compare-header">
          <h2 class="section-title">
            已选 {{ selectedRows.length }}/2 个方案
            <el-button
              v-if="selectedRows.length === 2"
              type="primary"
              @click="startCompare"
              style="margin-left: 16px;"
            >
              开始对比
            </el-button>
            <el-button @click="clearSelected" style="margin-left: 8px;">清空选择</el-button>
          </h2>
        </div>
        <div class="selected-cards">
          <div v-for="row in selectedRows" :key="row.id" class="selected-card">
            <el-tag :type="getModuleTagType(row.module_type)">
              {{ MODULE_NAMES[row.module_type] || row.module_type }}
            </el-tag>
            <span class="selected-date">{{ formatDate(row.created_at) }}</span>
            <el-button link type="danger" @click="selectForCompare(row)">移除</el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 方案详情弹窗 -->
    <el-dialog
      v-model="showSolutions"
      :title="`${currentModuleName} - 方案列表`"
      width="80%"
      :fullscreen="isMobile"
    >
      <div class="solutions-dialog">
        <div
          v-for="solution in currentSolutions"
          :key="solution.id"
          class="solution-item"
          :class="`type-${solution.solution_type}`"
        >
          <div class="solution-item-header">
            <el-tag :type="getTypeTag(solution.solution_type)" size="large">
              {{ getTypeLabel(solution.solution_type) }}
            </el-tag>
            <h3>{{ solution.title }}</h3>
          </div>
          <div class="solution-scores-row">
            <span class="score-chip">难度 {{ solution.difficulty_score }}/10</span>
            <span class="score-chip">成本 {{ solution.cost_score }}/10</span>
            <span class="score-chip">效果 {{ solution.effect_score }}/10</span>
            <span class="score-chip">周期 {{ solution.cycle_score }}/10</span>
          </div>
          <div class="solution-content-preview" v-html="renderMarkdown(solution.content.slice(0, 400) + '...')"></div>
        </div>
      </div>
    </el-dialog>

    <!-- 两方案横向对比弹窗 -->
    <el-dialog
      v-model="showCompareDialog"
      title="方案横向对比"
      width="95%"
      :fullscreen="isMobile"
    >
      <div v-if="compareResult.length > 0" class="compare-result">
        <el-table :data="compareTable" style="width: 100%" border>
          <el-table-column prop="dimension" label="对比维度" width="130" fixed />
          <el-table-column
            v-for="(col, idx) in compareColumns"
            :key="idx"
            :label="col.label"
            min-width="200"
          >
            <template #default="{ row }">
              <template v-if="row.type === 'score'">
                <el-rate
                  :model-value="row[col.key] / 2"
                  :max="5"
                  disabled
                  show-score
                />
              </template>
              <template v-else-if="row.type === 'tag'">
                <el-tag :type="row[col.key + '_tag']">{{ row[col.key] }}</el-tag>
              </template>
              <template v-else>
                <div class="compare-cell-text">{{ row[col.key] }}</div>
              </template>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { marked } from 'marked'
import { questionnaireApi } from '../api'

const router = useRouter()

const loading = ref(false)
const questionnaires = ref([])
const selectedRows = ref([])
const showSolutions = ref(false)
const showCompareDialog = ref(false)
const currentSolutions = ref([])
const currentModuleName = ref('')
const compareResult = ref([])
const isMobile = ref(window.innerWidth < 768)

const MODULE_NAMES = {
  idea_validation: 'Idea验证',
  brand_positioning: '品牌定位',
  product_planning: '产品规划',
  pricing_strategy: '定价策略',
  value_chain: '价值链规划',
  channel_layout: '渠道布局',
  marketing_plan: '营销策划',
  content_marketing: '内容营销',
  launch_plan: '上市落地',
  operation_iteration: '运营迭代',
}

const MODULE_COLORS = {
  idea_validation: '',
  brand_positioning: 'success',
  product_planning: 'warning',
  pricing_strategy: 'danger',
  value_chain: 'info',
  channel_layout: '',
  marketing_plan: 'success',
  content_marketing: 'warning',
  launch_plan: 'danger',
  operation_iteration: 'info',
}

onMounted(async () => {
  await fetchQuestionnaires()
  window.addEventListener('resize', () => {
    isMobile.value = window.innerWidth < 768
  })
})

const fetchQuestionnaires = async () => {
  loading.value = true
  try {
    const data = await questionnaireApi.getList()
    questionnaires.value = data.filter(q => q.status === 'completed')
  } catch (error) {
    ElMessage.error('获取历史方案失败')
  } finally {
    loading.value = false
  }
}

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleString('zh-CN')
}

const getModuleTagType = (moduleType) => {
  return MODULE_COLORS[moduleType] || ''
}

const getTypeLabel = (type) => {
  return { conservative: '保守型', innovative: '创新型', cost_optimized: '成本优化型' }[type] || type
}

const getTypeTag = (type) => {
  return { conservative: 'success', innovative: 'danger', cost_optimized: 'warning' }[type] || 'info'
}

const renderMarkdown = (content) => {
  if (!content) return ''
  return marked(content)
}

const isSelected = (row) => {
  return selectedRows.value.some(r => r.id === row.id)
}

const selectForCompare = (row) => {
  if (isSelected(row)) {
    selectedRows.value = selectedRows.value.filter(r => r.id !== row.id)
  } else {
    if (selectedRows.value.length >= 2) {
      ElMessage.warning('最多选择2个方案进行对比')
      return
    }
    selectedRows.value.push(row)
  }
}

const clearSelected = () => {
  selectedRows.value = []
}

const viewSolutions = async (row) => {
  try {
    currentModuleName.value = MODULE_NAMES[row.module_type] || row.module_type
    const data = await questionnaireApi.getSolutions(row.id)
    currentSolutions.value = data
    showSolutions.value = true
  } catch (error) {
    ElMessage.error('获取方案失败')
  }
}

const startCompare = async () => {
  if (selectedRows.value.length !== 2) return
  try {
    const [row1, row2] = selectedRows.value
    const [sols1, sols2] = await Promise.all([
      questionnaireApi.getSolutions(row1.id),
      questionnaireApi.getSolutions(row2.id),
    ])
    compareResult.value = [
      { label: `${MODULE_NAMES[row1.module_type]} - ${formatDate(row1.created_at)}`, key: 'a', solutions: sols1 },
      { label: `${MODULE_NAMES[row2.module_type]} - ${formatDate(row2.created_at)}`, key: 'b', solutions: sols2 },
    ]
    showCompareDialog.value = true
  } catch (error) {
    ElMessage.error('获取对比数据失败')
  }
}

const compareColumns = computed(() => {
  return compareResult.value.map(r => ({ label: r.label, key: r.key }))
})

const compareTable = computed(() => {
  if (compareResult.value.length < 2) return []
  const [c1, c2] = compareResult.value

  const getSol = (sols, type) => sols.find(s => s.solution_type === type) || {}

  const types = ['conservative', 'innovative', 'cost_optimized']
  const rows = []

  types.forEach(type => {
    const s1 = getSol(c1.solutions, type)
    const s2 = getSol(c2.solutions, type)
    const label = getTypeLabel(type)
    if (s1.id || s2.id) {
      rows.push({ dimension: `${label}·落地难度`, type: 'score', [c1.key]: s1.difficulty_score || 0, [c2.key]: s2.difficulty_score || 0 })
      rows.push({ dimension: `${label}·成本投入`, type: 'score', [c1.key]: s1.cost_score || 0, [c2.key]: s2.cost_score || 0 })
      rows.push({ dimension: `${label}·预期效果`, type: 'score', [c1.key]: s1.effect_score || 0, [c2.key]: s2.effect_score || 0 })
      rows.push({ dimension: `${label}·方案标题`, type: 'text', [c1.key]: s1.title || '-', [c2.key]: s2.title || '-' })
    }
  })

  return rows
})
</script>

<style scoped>
.compare-page {
  padding: 40px 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-title {
  font-size: 30px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 10px;
}

.page-description {
  font-size: 15px;
  color: #909399;
}

.questionnaires-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  margin-bottom: 24px;
}

.module-cell {
  display: flex;
  align-items: center;
}

.compare-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.selected-cards {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.selected-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  background: #f5f7fa;
}

.selected-date {
  font-size: 13px;
  color: #909399;
}

/* 方案弹窗 */
.solutions-dialog {
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-height: 65vh;
  overflow-y: auto;
  padding-right: 8px;
}

.solution-item {
  border-radius: 10px;
  padding: 20px;
  border-left: 4px solid #dcdfe6;
  background: #fafafa;
}

.solution-item.type-conservative { border-left-color: #67c23a; }
.solution-item.type-innovative { border-left-color: #f56c6c; }
.solution-item.type-cost_optimized { border-left-color: #e6a23c; }

.solution-item-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.solution-item-header h3 {
  margin: 0;
  font-size: 16px;
}

.solution-scores-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.score-chip {
  font-size: 12px;
  background: #ecf5ff;
  color: #409eff;
  padding: 4px 10px;
  border-radius: 20px;
}

.solution-content-preview {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
}

.solution-content-preview :deep(h2),
.solution-content-preview :deep(h3) {
  font-size: 14px;
  margin: 8px 0 4px;
}

/* 对比结果 */
.compare-result {
  overflow-x: auto;
}

.compare-cell-text {
  font-size: 13px;
  line-height: 1.5;
  color: #303133;
}
</style>
