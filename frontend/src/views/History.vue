<template>
  <div class="history-page">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <div class="header-left">
          <el-button link @click="$router.back()">
            <el-icon><ArrowLeft /></el-icon> 返回
          </el-button>
          <h1 class="page-title">历史记录中心</h1>
        </div>
        <div class="header-tabs">
          <el-radio-group v-model="activeTab" size="large">
            <el-radio-button label="questionnaires">我的问卷</el-radio-button>
            <el-radio-button label="solutions">我的方案</el-radio-button>
            <el-radio-button label="favorites">收藏方案</el-radio-button>
          </el-radio-group>
        </div>
      </div>

      <!-- 筛选栏 -->
      <div class="filter-bar">
        <div class="filter-left">
          <!-- 模块筛选 -->
          <el-select
            v-model="filterModule"
            placeholder="全部模块"
            clearable
            style="width: 150px"
            @change="handleFilterChange"
          >
            <el-option
              v-for="mod in modules"
              :key="mod.id"
              :label="mod.name"
              :value="mod.id"
            />
          </el-select>

          <!-- 状态筛选（仅问卷） -->
          <el-select
            v-if="activeTab === 'questionnaires'"
            v-model="filterStatus"
            placeholder="全部状态"
            clearable
            style="width: 120px"
            @change="handleFilterChange"
          >
            <el-option label="进行中" value="in_progress" />
            <el-option label="已完成" value="completed" />
          </el-select>

          <!-- 搜索 -->
          <el-input
            v-model="searchKeyword"
            placeholder="搜索方案标题..."
            clearable
            style="width: 220px"
            @keyup.enter="handleFilterChange"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </div>

        <div class="filter-right">
          <el-button type="primary" @click="$router.push('/modules')">
            <el-icon><Plus /></el-icon> 新建问卷
          </el-button>
        </div>
      </div>

      <!-- 问卷列表 -->
      <div v-if="activeTab === 'questionnaires'" class="list-section">
        <el-table
          :data="filteredQuestionnaires"
          v-loading="loading"
          style="width: 100%"
          @row-click="handleRowClick"
        >
          <el-table-column label="模块" width="150">
            <template #default="{ row }">
              <el-tag :type="getModuleTagType(row.module_type)" size="small">
                {{ getModuleName(row.module_type) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="row.status === 'completed' ? 'success' : 'warning'" size="small">
                {{ row.status === 'completed' ? '已完成' : '进行中' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="方案数" width="90" align="center">
            <template #default="{ row }">
              {{ row.solutions_count || 0 }}
            </template>
          </el-table-column>
          <el-table-column label="创建时间" width="180">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="更新时间" width="180">
            <template #default="{ row }">
              {{ formatDate(row.updated_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button
                v-if="row.status === 'completed'"
                link
                type="primary"
                @click.stop="viewSolutions(row)"
              >
                查看方案
              </el-button>
              <el-button
                v-else
                link
                type="primary"
                @click.stop="continueQuestionnaire(row)"
              >
                继续填写
              </el-button>
              <el-button link type="danger" @click.stop="deleteQuestionnaire(row)">
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页 -->
        <div class="pagination">
          <el-pagination
            v-model:current-page="page"
            v-model:page-size="pageSize"
            :total="total"
            :page-sizes="[10, 20, 50]"
            layout="total, sizes, prev, pager, next"
            @size-change="handleSizeChange"
            @current-change="handlePageChange"
          />
        </div>

        <el-empty v-if="!loading && filteredQuestionnaires.length === 0" description="暂无问卷记录" />
      </div>

      <!-- 方案列表 -->
      <div v-else class="list-section">
        <div class="solutions-grid">
          <div
            v-for="solution in filteredSolutions"
            :key="solution.id"
            class="solution-card"
            :class="`type-${solution.solution_type}`"
          >
            <div class="card-header">
              <div class="header-left">
                <el-tag :type="getModuleTagType(solution.module_type)" size="small">
                  {{ getModuleName(solution.module_type) }}
                </el-tag>
                <el-tag :type="getTypeTag(solution.solution_type)" size="small" style="margin-left: 8px;">
                  {{ getTypeLabel(solution.solution_type) }}
                </el-tag>
              </div>
              <el-button
                link
                :type="solution.is_favorite ? 'warning' : ''"
                @click="toggleFavorite(solution)"
              >
                <el-icon><Star :filled="solution.is_favorite" /></el-icon>
              </el-button>
            </div>
            <h3 class="solution-title" @click="viewSolutionDetail(solution)">{{ solution.title }}</h3>
            <p v-if="solution.summary" class="solution-summary">{{ solution.summary }}</p>
            <div class="solution-scores">
              <span class="score-item">难度 {{ solution.difficulty_score }}/10</span>
              <span class="score-item">成本 {{ solution.cost_score }}/10</span>
              <span class="score-item">效果 {{ solution.effect_score }}/10</span>
            </div>
            <div class="card-footer">
              <span class="create-time">{{ formatDate(solution.created_at) }}</span>
              <el-button type="primary" link @click="viewSolutionDetail(solution)">
                查看详情
              </el-button>
            </div>
          </div>
        </div>

        <!-- 分页 -->
        <div class="pagination">
          <el-pagination
            v-model:current-page="page"
            v-model:page-size="pageSize"
            :total="total"
            :page-sizes="[12, 24, 48]"
            layout="total, sizes, prev, pager, next"
            @size-change="handleSizeChange"
            @current-change="handlePageChange"
          />
        </div>

        <el-empty v-if="!loading && filteredSolutions.length === 0" description="暂无方案记录" />
      </div>
    </div>

    <!-- 方案详情弹窗 -->
    <el-dialog
      v-model="showDetail"
      title="方案详情"
      width="80%"
      :fullscreen="isMobile"
    >
      <div v-if="selectedSolution" class="solution-detail">
        <div class="detail-header">
          <el-tag :type="getModuleTagType(selectedSolution.module_type)" size="large">
            {{ getModuleName(selectedSolution.module_type) }}
          </el-tag>
          <el-tag :type="getTypeTag(selectedSolution.solution_type)" size="large" style="margin-left: 12px;">
            {{ getTypeLabel(selectedSolution.solution_type) }}
          </el-tag>
          <h2 class="detail-title">{{ selectedSolution.title }}</h2>
        </div>
        <div class="detail-scores">
          <div class="score-box">
            <span class="score-label">落地难度</span>
            <el-rate :model-value="selectedSolution.difficulty_score / 2" disabled show-score />
          </div>
          <div class="score-box">
            <span class="score-label">成本投入</span>
            <el-rate :model-value="selectedSolution.cost_score / 2" disabled show-score />
          </div>
          <div class="score-box">
            <span class="score-label">预期效果</span>
            <el-rate :model-value="selectedSolution.effect_score / 2" disabled show-score />
          </div>
          <div class="score-box">
            <span class="score-label">落地周期</span>
            <el-rate :model-value="selectedSolution.cycle_score / 2" disabled show-score />
          </div>
        </div>
        <div class="detail-content" v-html="renderMarkdown(selectedSolution.content)"></div>
      </div>
      <template #footer>
        <el-button @click="showDetail = false">关闭</el-button>
        <el-button
          :type="selectedSolution?.is_favorite ? 'warning' : 'default'"
          @click="toggleFavorite(selectedSolution); showDetail = false"
        >
          {{ selectedSolution?.is_favorite ? '取消收藏' : '收藏方案' }}
        </el-button>
        <el-button type="primary" @click="exportSolution(selectedSolution)">
          <el-icon><Download /></el-icon> 导出 PDF
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Search, Plus, Star, Download } from '@element-plus/icons-vue'
import { marked } from 'marked'
import { questionnaireApi, moduleApi } from '../api'

const router = useRouter()

// 数据
const loading = ref(false)
const activeTab = ref('questionnaires')
const modules = ref([])
const questionnaires = ref([])
const solutions = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(activeTab.value === 'solutions' ? 12 : 10)

// 筛选
const filterModule = ref('')
const filterStatus = ref('')
const searchKeyword = ref('')

// 详情弹窗
const showDetail = ref(false)
const selectedSolution = ref(null)
const isMobile = ref(window.innerWidth < 768)

// 模块名称映射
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

// 计算属性：过滤后的数据
const filteredQuestionnaires = computed(() => {
  let result = questionnaires.value
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    result = result.filter(q => {
      const moduleName = getModuleName(q.module_type).toLowerCase()
      return moduleName.includes(keyword)
    })
  }
  return result
})

const filteredSolutions = computed(() => {
  let result = solutions.value
  if (activeTab.value === 'favorites') {
    result = result.filter(s => s.is_favorite)
  }
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    result = result.filter(s => 
      s.title?.toLowerCase().includes(keyword) ||
      s.summary?.toLowerCase().includes(keyword)
    )
  }
  return result
})

// 获取模块列表
const fetchModules = async () => {
  try {
    const data = await moduleApi.getList()
    modules.value = data
  } catch (error) {
    console.error('获取模块列表失败:', error)
  }
}

// 获取问卷列表
const fetchQuestionnaires = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value
    }
    if (filterModule.value) params.module_type = filterModule.value
    if (filterStatus.value) params.status = filterStatus.value

    const data = await questionnaireApi.getList(params)
    questionnaires.value = data.items
    total.value = data.total
  } catch (error) {
    ElMessage.error('获取问卷列表失败')
  } finally {
    loading.value = false
  }
}

// 获取方案列表
const fetchSolutions = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value
    }
    if (filterModule.value) params.module_type = filterModule.value
    if (activeTab.value === 'favorites') params.is_favorite = true

    const data = await questionnaireApi.getAllSolutions(params)
    solutions.value = data.items
    total.value = data.total
  } catch (error) {
    ElMessage.error('获取方案列表失败')
  } finally {
    loading.value = false
  }
}

// 加载数据
const loadData = () => {
  if (activeTab.value === 'questionnaires') {
    fetchQuestionnaires()
  } else {
    fetchSolutions()
  }
}

// 筛选变化
const handleFilterChange = () => {
  page.value = 1
  loadData()
}

// 分页
const handleSizeChange = (size) => {
  pageSize.value = size
  page.value = 1
  loadData()
}

const handlePageChange = (p) => {
  page.value = p
  loadData()
}

// 行点击
const handleRowClick = (row) => {
  if (row.status === 'completed') {
    viewSolutions(row)
  } else {
    continueQuestionnaire(row)
  }
}

// 查看方案
const viewSolutions = (row) => {
  router.push(`/solutions/${row.id}`)
}

// 继续填写
const continueQuestionnaire = (row) => {
  router.push(`/questionnaire/${row.module_type}?id=${row.id}`)
}

// 删除问卷
const deleteQuestionnaire = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除这个问卷吗？删除后无法恢复。', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await questionnaireApi.delete(row.id)
    ElMessage.success('删除成功')
    fetchQuestionnaires()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 查看方案详情
const viewSolutionDetail = async (solution) => {
  try {
    const data = await questionnaireApi.getSolutionDetail(solution.id)
    selectedSolution.value = data
    showDetail.value = true
  } catch (error) {
    ElMessage.error('获取方案详情失败')
  }
}

// 收藏/取消收藏
const toggleFavorite = async (solution) => {
  try {
    await questionnaireApi.toggleFavorite(solution.id)
    solution.is_favorite = !solution.is_favorite
    ElMessage.success(solution.is_favorite ? '已收藏' : '已取消收藏')
    // 如果在收藏标签页，刷新列表
    if (activeTab.value === 'favorites' && !solution.is_favorite) {
      fetchSolutions()
    }
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 导出方案为 PDF
const exportSolution = (solution) => {
  if (!solution) return
  const token = localStorage.getItem('token')
  const url = questionnaireApi.exportSolution(solution.id)
  // 带 token 打开导出页面，然后用户可以用浏览器打印为 PDF
  const exportUrl = `${url}?token=${token}`
  window.open(exportUrl, '_blank')
}

// 格式化
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

const getModuleName = (type) => MODULE_NAMES[type] || type
const getModuleTagType = (type) => MODULE_COLORS[type] || ''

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

// 监听标签页变化
watch(activeTab, () => {
  page.value = 1
  pageSize.value = activeTab.value === 'solutions' ? 12 : 10
  loadData()
})

onMounted(() => {
  fetchModules()
  loadData()
  window.addEventListener('resize', () => {
    isMobile.value = window.innerWidth < 768
  })
})
</script>

<style scoped>
.history-page {
  padding: 24px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.container {
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.page-title {
  font-size: 22px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

/* 筛选栏 */
.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  background: white;
  padding: 16px 20px;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.filter-left {
  display: flex;
  gap: 12px;
}

/* 列表区域 */
.list-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

/* 方案网格 */
.solutions-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.solution-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #e4e7ed;
  transition: all 0.3s;
  cursor: pointer;
}

.solution-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.solution-card.type-conservative {
  border-top: 3px solid #67c23a;
}

.solution-card.type-innovative {
  border-top: 3px solid #f56c6c;
}

.solution-card.type-cost_optimized {
  border-top: 3px solid #e6a23c;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.solution-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px;
  line-height: 1.4;
  cursor: pointer;
}

.solution-title:hover {
  color: #00a89e;
}

.solution-summary {
  font-size: 13px;
  color: #606266;
  line-height: 1.5;
  margin-bottom: 12px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.solution-scores {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.score-item {
  font-size: 12px;
  color: #909399;
  background: #f5f7fa;
  padding: 4px 8px;
  border-radius: 4px;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #e4e7ed;
}

.create-time {
  font-size: 12px;
  color: #909399;
}

/* 分页 */
.pagination {
  margin-top: 24px;
  display: flex;
  justify-content: flex-end;
}

/* 详情弹窗 */
.solution-detail {
  max-height: 60vh;
  overflow-y: auto;
}

.detail-header {
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e4e7ed;
}

.detail-title {
  margin: 12px 0 0;
  font-size: 20px;
  color: #303133;
}

.detail-scores {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  margin-bottom: 20px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.score-box {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.score-label {
  font-size: 13px;
  color: #606266;
}

.detail-content {
  font-size: 14px;
  line-height: 1.8;
}

.detail-content :deep(h2) {
  font-size: 18px;
  color: #303133;
  margin: 20px 0 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e4e7ed;
}

.detail-content :deep(h3) {
  font-size: 16px;
  color: #303133;
  margin: 16px 0 8px;
}

.detail-content :deep(p) {
  margin: 8px 0;
  color: #606266;
}

@media (max-width: 1200px) {
  .solutions-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }

  .filter-bar {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }

  .filter-left {
    flex-wrap: wrap;
  }

  .solutions-grid {
    grid-template-columns: 1fr;
  }

  .detail-scores {
    grid-template-columns: 1fr;
  }
}
</style>
