<template>
  <div class="questionnaire-page">
    <div class="container">
      <!-- 头部 -->
      <div class="page-header">
        <div class="header-left">
          <el-button link @click="$router.back()">
            <el-icon><ArrowLeft /></el-icon> 返回
          </el-button>
          <h1 class="page-title">{{ moduleName }}</h1>
        </div>
        <div class="progress-info">
          <span class="progress-text">问题 {{ currentIndex + 1 }} / {{ questions.length }}</span>
          <el-progress
            :percentage="progressPercent"
            :stroke-width="8"
            :show-text="false"
            class="progress-bar"
          />
        </div>
      </div>
      
      <!-- 问题区域 -->
      <div v-if="currentQuestion" class="question-card">
        <div class="question-header">
          <span v-if="currentQuestion.required" class="required-mark">*</span>
          <h2 class="question-title">{{ currentQuestion.question }}</h2>
        </div>
        
        <p v-if="currentQuestion.tips" class="question-tips">
          <el-icon><InfoFilled /></el-icon>
          {{ currentQuestion.tips }}
        </p>
        
        <!-- 文本输入 -->
        <div v-if="currentQuestion.type === 'text'" class="answer-area">
          <el-input
            v-model="answers[currentQuestion.id]"
            :placeholder="currentQuestion.placeholder"
            size="large"
            clearable
          />
        </div>
        
        <!-- 文本域 -->
        <div v-else-if="currentQuestion.type === 'textarea'" class="answer-area">
          <el-input
            v-model="answers[currentQuestion.id]"
            type="textarea"
            :rows="5"
            :placeholder="currentQuestion.placeholder"
            resize="none"
          />
        </div>
        
        <!-- 单选 -->
        <div v-else-if="currentQuestion.type === 'select'" class="answer-area">
          <el-radio-group v-model="answers[currentQuestion.id]" class="radio-group">
            <el-radio
              v-for="option in currentQuestion.options"
              :key="option"
              :label="option"
              class="radio-item"
            >
              {{ option }}
            </el-radio>
          </el-radio-group>
        </div>
        
        <!-- 多选 -->
        <div v-else-if="currentQuestion.type === 'multi_select'" class="answer-area">
          <el-checkbox-group v-model="answers[currentQuestion.id]" class="checkbox-group">
            <el-checkbox
              v-for="option in currentQuestion.options"
              :key="option"
              :label="option"
              class="checkbox-item"
            >
              {{ option }}
            </el-checkbox>
          </el-checkbox-group>
        </div>
        
        <!-- 导航按钮 -->
        <div class="nav-buttons">
          <el-button
            v-if="currentIndex > 0"
            @click="prevQuestion"
          >
            <el-icon><ArrowLeft /></el-icon> 上一步
          </el-button>
          <el-button
            v-if="currentIndex < questions.length - 1"
            type="primary"
            :disabled="!canProceed"
            @click="nextQuestion"
          >
            下一步 <el-icon><ArrowRight /></el-icon>
          </el-button>
          <el-button
            v-else
            type="primary"
            :loading="submitting"
            :disabled="!canProceed"
            @click="submitQuestionnaire"
          >
            生成方案
          </el-button>
        </div>
      </div>
      
      <!-- 侧边栏：问题列表 -->
      <div class="sidebar">
        <h3 class="sidebar-title">问题导航</h3>
        <div class="question-nav">
          <div
            v-for="(q, index) in questions"
            :key="q.id"
            class="nav-item"
            :class="{
              'active': index === currentIndex,
              'answered': isAnswered(q.id),
              'required': q.required
            }"
            @click="goToQuestion(index)"
          >
            <span class="nav-number">{{ index + 1 }}</span>
            <span class="nav-text">{{ q.question.slice(0, 20) }}...</span>
            <el-icon v-if="isAnswered(q.id)" class="nav-check"><Check /></el-icon>
          </div>
        </div>
      </div>
    </div>

    <!-- AI模型选择弹窗 -->
    <el-dialog
      v-model="showModelDialog"
      title="选择 AI 模型"
      width="500px"
      :close-on-click-modal="false"
    >
      <div class="model-selection">
        <p class="model-intro">选择用于生成品牌方案的 AI 模型：</p>
        <el-radio-group v-model="selectedModel" class="model-options">
          <el-radio label="kimi" class="model-option">
            <div class="model-info">
              <span class="model-name">🌙 Kimi (推荐)</span>
              <span class="model-desc">Moonshot AI，中文理解能力强，生成速度快</span>
            </div>
          </el-radio>
          <el-radio label="deepseek" class="model-option">
            <div class="model-info">
              <span class="model-name">🧠 DeepSeek</span>
              <span class="model-desc">推理能力强，适合复杂品牌策略生成</span>
            </div>
          </el-radio>
          <el-radio label="tongyi" class="model-option">
            <div class="model-info">
              <span class="model-name">🤖 通义千问</span>
              <span class="model-desc">阿里出品，国内合规性好</span>
            </div>
          </el-radio>
          <el-radio label="mock" class="model-option">
            <div class="model-info">
              <span class="model-name">📋 演示模式</span>
              <span class="model-desc">使用预设模板，无需 API Key</span>
            </div>
          </el-radio>
        </el-radio-group>
        <el-alert
          :title="modelDescriptions[selectedModel]"
          type="info"
          :closable="false"
          class="model-alert"
        />
      </div>
      <template #footer>
        <el-button @click="showModelDialog = false">取消</el-button>
        <el-button type="primary" @click="confirmSubmit" :loading="submitting">
          开始生成方案
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { moduleApi, questionnaireApi } from '../api'

const route = useRoute()
const router = useRouter()
const moduleId = route.params.moduleId
const questionnaireId = ref(route.query.id)

const moduleName = ref('')
const questions = ref([])
const answers = ref({})
const currentIndex = ref(0)
const submitting = ref(false)
const showModelDialog = ref(false)
const selectedModel = ref('kimi')

const modelDescriptions = {
  kimi: 'Moonshot AI，中文理解能力强，生成速度快，新用户有免费额度',
  deepseek: 'DeepSeek V3，推理能力强，适合复杂品牌策略生成',
  tongyi: '阿里通义千问，国内合规性好，中文表现优秀',
  mock: '演示模式，使用预设模板生成方案，无需API Key'
}

const currentQuestion = computed(() => questions.value[currentIndex.value])

const progressPercent = computed(() => {
  return Math.round(((currentIndex.value + 1) / questions.value.length) * 100)
})

const canProceed = computed(() => {
  const q = currentQuestion.value
  if (!q) return false
  if (!q.required) return true
  
  const answer = answers.value[q.id]
  if (Array.isArray(answer)) {
    return answer.length > 0
  }
  return !!answer
})

onMounted(async () => {
  await fetchModuleDetail()
  if (questionnaireId.value) {
    await fetchQuestionnaire()
  }
  
  // 初始化多选答案为数组
  questions.value.forEach(q => {
    if (q.type === 'multi_select' && !Array.isArray(answers.value[q.id])) {
      answers.value[q.id] = []
    }
  })
})

const fetchModuleDetail = async () => {
  try {
    const data = await moduleApi.getDetail(moduleId)
    moduleName.value = data.name
    questions.value = data.questions
  } catch (error) {
    ElMessage.error('获取模块详情失败')
  }
}

const fetchQuestionnaire = async () => {
  try {
    const data = await questionnaireApi.getDetail(questionnaireId.value)
    answers.value = data.answers || {}
  } catch (error) {
    ElMessage.error('获取问卷信息失败')
  }
}

const isAnswered = (questionId) => {
  const answer = answers.value[questionId]
  if (Array.isArray(answer)) {
    return answer.length > 0
  }
  return !!answer
}

const saveProgress = async () => {
  if (!questionnaireId.value) return
  
  try {
    await questionnaireApi.saveAnswers(questionnaireId.value, answers.value)
  } catch (error) {
    console.error('保存进度失败:', error)
  }
}

const nextQuestion = async () => {
  await saveProgress()
  if (currentIndex.value < questions.value.length - 1) {
    currentIndex.value++
  }
}

const prevQuestion = () => {
  if (currentIndex.value > 0) {
    currentIndex.value--
  }
}

const goToQuestion = (index) => {
  currentIndex.value = index
}

const submitQuestionnaire = async () => {
  // 检查必填项
  const unanswered = questions.value.filter(q => {
    if (!q.required) return false
    const answer = answers.value[q.id]
    if (Array.isArray(answer)) return answer.length === 0
    return !answer
  })
  
  if (unanswered.length > 0) {
    ElMessage.warning(`还有 ${unanswered.length} 个必填问题未回答`)
    return
  }
  
  // 显示模型选择弹窗
  showModelDialog.value = true
}

const confirmSubmit = async () => {
  showModelDialog.value = false
  
  try {
    submitting.value = true
    await questionnaireApi.saveAnswers(questionnaireId.value, answers.value)
    await questionnaireApi.submit(questionnaireId.value, selectedModel.value)
    
    ElMessage.success('方案生成成功！')
    router.push(`/solutions/${questionnaireId.value}`)
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '提交失败')
  } finally {
    submitting.value = false
  }
}

// 自动保存（防抖）
let saveTimer = null
watch(answers, () => {
  clearTimeout(saveTimer)
  saveTimer = setTimeout(saveProgress, 2000)
}, { deep: true })
</script>

<style scoped>
.questionnaire-page {
  padding: 24px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1fr 280px;
  gap: 24px;
}

.page-header {
  grid-column: 1 / -1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: white;
  padding: 20px 24px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.progress-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.progress-text {
  font-size: 14px;
  color: #606266;
  white-space: nowrap;
}

.progress-bar {
  width: 150px;
}

.question-card {
  background: white;
  border-radius: 12px;
  padding: 32px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  min-height: 400px;
  display: flex;
  flex-direction: column;
}

.question-header {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-bottom: 12px;
}

.required-mark {
  color: #f56c6c;
  font-size: 20px;
  line-height: 1;
}

.question-title {
  font-size: 22px;
  font-weight: 600;
  color: #303133;
  line-height: 1.4;
  margin: 0;
}

.question-tips {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #909399;
  margin-bottom: 24px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.answer-area {
  flex: 1;
  margin-bottom: 32px;
}

.radio-group,
.checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.radio-item,
.checkbox-item {
  padding: 16px;
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  transition: all 0.3s;
  margin: 0;
  height: auto;
}

.radio-item:hover,
.checkbox-item:hover {
  border-color: #00a89e;
  background: #f5f7fa;
}

.radio-item.is-checked,
.checkbox-item.is-checked {
  border-color: #00a89e;
  background: #e6f7f6;
}

.nav-buttons {
  display: flex;
  justify-content: space-between;
  padding-top: 24px;
  border-top: 1px solid #e4e7ed;
}

.sidebar {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  height: fit-content;
  position: sticky;
  top: 84px;
}

.sidebar-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 16px;
}

.question-nav {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 13px;
}

.nav-item:hover {
  background: #f5f7fa;
}

.nav-item.active {
  background: #f0f5ff;
  color: #667eea;
}

.nav-item.answered .nav-number {
  background: #67c23a;
  color: white;
}

.nav-item.required .nav-number::after {
  content: '*';
  color: #f56c6c;
  margin-left: 2px;
}

.nav-number {
  width: 24px;
  height: 24px;
  background: #e4e7ed;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.nav-text {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.nav-check {
  color: #67c23a;
  font-size: 14px;
}

@media (max-width: 900px) {
  .container {
    grid-template-columns: 1fr;
  }
  
  .sidebar {
    display: none;
  }
}

/* AI模型选择弹窗样式 */
.model-selection {
  padding: 10px 0;
}

.model-intro {
  margin-bottom: 20px;
  color: #606266;
  font-size: 14px;
}

.model-options {
  display: flex;
  flex-direction: column;
  gap: 12px;
  width: 100%;
}

.model-option {
  margin-right: 0;
  height: auto;
  padding: 12px;
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  transition: all 0.3s;
}

.model-option:hover {
  border-color: #409eff;
  background: #f5f7fa;
}

.model-option.is-checked {
  border-color: #409eff;
  background: #ecf5ff;
}

.model-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-left: 8px;
}

.model-name {
  font-weight: 600;
  font-size: 15px;
  color: #303133;
}

.model-desc {
  font-size: 13px;
  color: #909399;
}

.model-alert {
  margin-top: 20px;
}
</style>
