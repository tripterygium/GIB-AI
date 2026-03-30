<template>
  <div class="recharge-page">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <h1 class="page-title">账户充值</h1>
        <p class="page-description">充值后可使用全部功能模块</p>
      </div>

      <!-- 余额卡片 -->
      <div class="balance-card">
        <div class="balance-info">
          <div class="balance-label">当前余额</div>
          <div class="balance-value">¥{{ balance.toFixed(2) }}</div>
        </div>
        <div class="balance-stats">
          <div class="stat">
            <span class="stat-label">累计充值</span>
            <span class="stat-value recharge">+¥{{ totalRecharge.toFixed(2) }}</span>
          </div>
          <div class="stat">
            <span class="stat-label">累计消费</span>
            <span class="stat-value consume">-¥{{ totalConsumption.toFixed(2) }}</span>
          </div>
        </div>
      </div>

      <!-- 充值金额选择 -->
      <div class="recharge-section">
        <h3 class="section-title">选择充值金额</h3>
        <div class="amount-options">
          <div
            v-for="option in amountOptions"
            :key="option.value"
            class="amount-option"
            :class="{ active: selectedAmount === option.value, custom: option.custom }"
            @click="selectAmount(option)"
          >
            <div class="amount-value">¥{{ option.value }}</div>
            <div v-if="option.bonus > 0" class="amount-bonus">送¥{{ option.bonus }}</div>
          </div>
        </div>

        <!-- 自定义金额 -->
        <div v-if="isCustomAmount" class="custom-amount-input">
          <el-input-number
            v-model="customAmount"
            :min="1"
            :max="100000"
            :precision="2"
            :step="100"
            size="large"
            style="width: 200px"
          />
          <span class="unit">元</span>
        </div>
      </div>

      <!-- 支付方式 -->
      <div class="payment-section">
        <h3 class="section-title">选择支付方式</h3>
        <div class="payment-options">
          <div
            class="payment-option"
            :class="{ active: paymentMethod === 'alipay' }"
            @click="paymentMethod = 'alipay'"
          >
            <div class="payment-icon alipay">支</div>
            <div class="payment-info">
              <div class="payment-name">支付宝</div>
              <div class="payment-desc">快捷支付，即时到账</div>
            </div>
            <el-radio v-model="paymentMethod" label="alipay" />
          </div>
          <div
            class="payment-option"
            :class="{ active: paymentMethod === 'wechat' }"
            @click="paymentMethod = 'wechat'"
          >
            <div class="payment-icon wechat">微</div>
            <div class="payment-info">
              <div class="payment-name">微信支付</div>
              <div class="payment-desc">微信扫码，安全便捷</div>
            </div>
            <el-radio v-model="paymentMethod" label="wechat" />
          </div>
        </div>
      </div>

      <!-- 充值按钮 -->
      <div class="recharge-action">
        <div class="recharge-summary">
          <span class="summary-label">应付金额：</span>
          <span class="summary-value">¥{{ finalAmount.toFixed(2) }}</span>
        </div>
        <el-button
          type="primary"
          size="large"
          class="recharge-btn"
          :loading="loading"
          @click="handleRecharge"
        >
          立即充值
        </el-button>
        <p class="recharge-tips">充值即表示同意《充值服务协议》</p>
      </div>

      <!-- 充值记录 -->
      <div class="history-section">
        <div class="history-header">
          <h3 class="section-title">充值记录</h3>
          <el-button link @click="$router.push('/orders')">
            查看全部 <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
        <el-table :data="recentOrders" style="width: 100%" v-loading="ordersLoading">
          <el-table-column label="订单号" prop="order_no" width="180" />
          <el-table-column label="金额" width="120">
            <template #default="{ row }">
              <span class="amount-positive">+¥{{ row.amount.toFixed(2) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)" size="small">
                {{ getStatusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="时间" prop="created_at" />
        </el-table>
        <el-empty v-if="!ordersLoading && recentOrders.length === 0" description="暂无充值记录" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowRight } from '@element-plus/icons-vue'
import { paymentApi } from '../api'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

// 数据
const balance = ref(0)
const totalRecharge = ref(0)
const totalConsumption = ref(0)
const loading = ref(false)
const ordersLoading = ref(false)
const recentOrders = ref([])

// 充值选项
const amountOptions = [
  { value: 100, bonus: 0 },
  { value: 300, bonus: 30 },
  { value: 500, bonus: 60 },
  { value: 1000, bonus: 150 },
  { value: 0, bonus: 0, custom: true }
]

const selectedAmount = ref(100)
const customAmount = ref(100)
const isCustomAmount = computed(() => selectedAmount.value === 0)
const paymentMethod = ref('alipay')

// 最终金额
const finalAmount = computed(() => {
  return isCustomAmount.value ? customAmount.value : selectedAmount.value
})

// 获取余额信息
const fetchBalance = async () => {
  try {
    const data = await paymentApi.getBalance()
    balance.value = data.balance
    totalRecharge.value = data.total_recharge
    totalConsumption.value = data.total_consumption
  } catch (error) {
    console.error('获取余额失败:', error)
  }
}

// 获取充值记录
const fetchOrders = async () => {
  ordersLoading.value = true
  try {
    const data = await paymentApi.getOrders({ order_type: 'recharge', page_size: 5 })
    recentOrders.value = data.items
  } catch (error) {
    console.error('获取订单失败:', error)
  } finally {
    ordersLoading.value = false
  }
}

// 选择金额
const selectAmount = (option) => {
  selectedAmount.value = option.value
  if (option.custom) {
    customAmount.value = 100
  }
}

// 状态显示
const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    paid: 'success',
    failed: 'danger',
    refunded: 'info'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待支付',
    paid: '已支付',
    failed: '失败',
    refunded: '已退款'
  }
  return texts[status] || status
}

// 充值
const handleRecharge = async () => {
  const amount = finalAmount.value
  if (amount < 1) {
    ElMessage.warning('充值金额不能小于1元')
    return
  }

  loading.value = true
  try {
    const data = await paymentApi.recharge(amount, paymentMethod.value)
    if (data.success) {
      ElMessage.success(`充值成功！金额：¥${amount.toFixed(2)}`)
      // 刷新余额
      await fetchBalance()
      // 刷新记录
      await fetchOrders()
      // 更新用户信息
      await userStore.fetchProfile()
    } else {
      ElMessage.error(data.message || '充值失败')
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '充值失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchBalance()
  fetchOrders()
})
</script>

<style scoped>
.recharge-page {
  padding: 40px 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.container {
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 32px;
}

.page-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.page-description {
  font-size: 15px;
  color: #909399;
}

/* 余额卡片 */
.balance-card {
  background: linear-gradient(135deg, #00d4c8 0%, #00a89e 100%);
  border-radius: 16px;
  padding: 32px;
  color: white;
  margin-bottom: 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.balance-label {
  font-size: 14px;
  opacity: 0.9;
  margin-bottom: 8px;
}

.balance-value {
  font-size: 42px;
  font-weight: 700;
}

.balance-stats {
  display: flex;
  gap: 32px;
}

.stat {
  text-align: center;
}

.stat-label {
  display: block;
  font-size: 13px;
  opacity: 0.8;
  margin-bottom: 4px;
}

.stat-value {
  font-size: 18px;
  font-weight: 600;
}

.stat-value.recharge {
  color: #ffd700;
}

.stat-value.consume {
  color: #ffcccc;
}

/* 充值区域 */
.recharge-section,
.payment-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 20px;
}

.amount-options {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.amount-option {
  border: 2px solid #e4e7ed;
  border-radius: 10px;
  padding: 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  position: relative;
}

.amount-option:hover {
  border-color: #00a89e;
}

.amount-option.active {
  border-color: #00a89e;
  background: #f0f9f8;
}

.amount-option.custom {
  display: flex;
  align-items: center;
  justify-content: center;
  color: #606266;
}

.amount-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.amount-bonus {
  position: absolute;
  top: -10px;
  right: -10px;
  background: #f56c6c;
  color: white;
  font-size: 12px;
  padding: 4px 8px;
  border-radius: 10px;
}

.custom-amount-input {
  margin-top: 20px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.unit {
  color: #606266;
}

/* 支付方式 */
.payment-options {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.payment-option {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border: 2px solid #e4e7ed;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s;
}

.payment-option:hover {
  border-color: #00a89e;
}

.payment-option.active {
  border-color: #00a89e;
  background: #f0f9f8;
}

.payment-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 600;
  color: white;
}

.payment-icon.alipay {
  background: #1677ff;
}

.payment-icon.wechat {
  background: #07c160;
}

.payment-info {
  flex: 1;
}

.payment-name {
  font-size: 15px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
}

.payment-desc {
  font-size: 13px;
  color: #909399;
}

/* 充值按钮 */
.recharge-action {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  text-align: center;
}

.recharge-summary {
  margin-bottom: 16px;
}

.summary-label {
  font-size: 14px;
  color: #606266;
}

.summary-value {
  font-size: 28px;
  font-weight: 700;
  color: #f56c6c;
}

.recharge-btn {
  width: 100%;
  height: 48px;
  font-size: 17px;
  background: linear-gradient(135deg, #00d4c8 0%, #00a89e 100%);
  border: none;
}

.recharge-btn:hover {
  opacity: 0.9;
}

.recharge-tips {
  margin-top: 12px;
  font-size: 12px;
  color: #909399;
}

/* 历史记录 */
.history-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.amount-positive {
  color: #67c23a;
  font-weight: 500;
}

@media (max-width: 768px) {
  .balance-card {
    flex-direction: column;
    gap: 24px;
    text-align: center;
  }

  .balance-stats {
    width: 100%;
    justify-content: space-around;
  }

  .amount-options {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
