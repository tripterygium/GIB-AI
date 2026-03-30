<template>
  <div class="orders-page">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <div class="header-left">
          <el-button link @click="$router.back()">
            <el-icon><ArrowLeft /></el-icon> 返回
          </el-button>
          <h1 class="page-title">账单明细</h1>
        </div>
      </div>

      <!-- 统计卡片 -->
      <div class="stats-cards">
        <div class="stat-card">
          <div class="stat-icon recharge">
            <el-icon><Wallet /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-label">累计充值</div>
            <div class="stat-value">¥{{ totalRecharge.toFixed(2) }}</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon consume">
            <el-icon><ShoppingBag /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-label">累计消费</div>
            <div class="stat-value">¥{{ totalConsumption.toFixed(2) }}</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon balance">
            <el-icon><Money /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-label">当前余额</div>
            <div class="stat-value">¥{{ balance.toFixed(2) }}</div>
          </div>
        </div>
      </div>

      <!-- 筛选栏 -->
      <div class="filter-bar">
        <el-radio-group v-model="filterType" @change="handleFilterChange">
          <el-radio-button label="">全部</el-radio-button>
          <el-radio-button label="recharge">充值</el-radio-button>
          <el-radio-button label="consumption">消费</el-radio-button>
          <el-radio-button label="refund">退款</el-radio-button>
        </el-radio-group>
        <el-button type="primary" @click="$router.push('/recharge')">
          <el-icon><Plus /></el-icon> 充值
        </el-button>
      </div>

      <!-- 订单列表 -->
      <div class="orders-list">
        <el-table
          :data="orders"
          v-loading="loading"
          style="width: 100%"
          @row-click="viewOrderDetail"
        >
          <el-table-column label="类型" width="100">
            <template #default="{ row }">
              <el-tag :type="getTypeType(row.order_type)" size="small">
                {{ getTypeText(row.order_type) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="金额" width="120">
            <template #default="{ row }">
              <span :class="getAmountClass(row.amount)">
                {{ row.amount > 0 ? '+' : '' }}¥{{ Math.abs(row.amount).toFixed(2) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column label="描述" prop="description" show-overflow-tooltip />
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)" size="small">
                {{ getStatusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="时间" width="180">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button link type="primary" @click.stop="viewOrderDetail(row)">
                详情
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

        <el-empty v-if="!loading && orders.length === 0" description="暂无账单记录" />
      </div>
    </div>

    <!-- 订单详情弹窗 -->
    <el-dialog
      v-model="showDetail"
      title="订单详情"
      width="500px"
    >
      <div v-if="selectedOrder" class="order-detail">
        <div class="detail-row">
          <span class="detail-label">订单号</span>
          <span class="detail-value">{{ selectedOrder.order_no }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">类型</span>
          <span class="detail-value">
            <el-tag :type="getTypeType(selectedOrder.order_type)" size="small">
              {{ getTypeText(selectedOrder.order_type) }}
            </el-tag>
          </span>
        </div>
        <div class="detail-row">
          <span class="detail-label">金额</span>
          <span :class="['detail-value', 'amount', getAmountClass(selectedOrder.amount)]">
            {{ selectedOrder.amount > 0 ? '+' : '' }}¥{{ Math.abs(selectedOrder.amount).toFixed(2) }}
          </span>
        </div>
        <div class="detail-row">
          <span class="detail-label">状态</span>
          <span class="detail-value">
            <el-tag :type="getStatusType(selectedOrder.status)" size="small">
              {{ getStatusText(selectedOrder.status) }}
            </el-tag>
          </span>
        </div>
        <div class="detail-row">
          <span class="detail-label">支付方式</span>
          <span class="detail-value">{{ getPaymentMethodText(selectedOrder.payment_method) }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">描述</span>
          <span class="detail-value">{{ selectedOrder.description || '-' }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">变动前余额</span>
          <span class="detail-value">¥{{ selectedOrder.balance_before?.toFixed(2) || '0.00' }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">变动后余额</span>
          <span class="detail-value">¥{{ selectedOrder.balance_after?.toFixed(2) || '0.00' }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">创建时间</span>
          <span class="detail-value">{{ formatDate(selectedOrder.created_at) }}</span>
        </div>
        <div v-if="selectedOrder.paid_at" class="detail-row">
          <span class="detail-label">支付时间</span>
          <span class="detail-value">{{ formatDate(selectedOrder.paid_at) }}</span>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ArrowLeft, Wallet, ShoppingBag, Money, Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { paymentApi } from '../api'

// 数据
const loading = ref(false)
const orders = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const filterType = ref('')
const balance = ref(0)
const totalRecharge = ref(0)
const totalConsumption = ref(0)

// 详情弹窗
const showDetail = ref(false)
const selectedOrder = ref(null)

// 获取订单列表
const fetchOrders = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value
    }
    if (filterType.value) {
      params.order_type = filterType.value
    }
    const data = await paymentApi.getOrders(params)
    orders.value = data.items
    total.value = data.total
  } catch (error) {
    ElMessage.error('获取订单失败')
  } finally {
    loading.value = false
  }
}

// 获取余额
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

// 筛选
const handleFilterChange = () => {
  page.value = 1
  fetchOrders()
}

// 分页
const handleSizeChange = (size) => {
  pageSize.value = size
  page.value = 1
  fetchOrders()
}

const handlePageChange = (p) => {
  page.value = p
  fetchOrders()
}

// 查看详情
const viewOrderDetail = async (row) => {
  try {
    const data = await paymentApi.getOrderDetail(row.order_no)
    selectedOrder.value = data
    showDetail.value = true
  } catch (error) {
    ElMessage.error('获取订单详情失败')
  }
}

// 格式化
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

const getTypeType = (type) => {
  const types = {
    recharge: 'success',
    consumption: 'warning',
    refund: 'info'
  }
  return types[type] || 'info'
}

const getTypeText = (type) => {
  const texts = {
    recharge: '充值',
    consumption: '消费',
    refund: '退款'
  }
  return texts[type] || type
}

const getStatusType = (status) => {
  const types = {
    pending: 'warning',
    paid: 'success',
    failed: 'danger',
    refunded: 'info',
    cancelled: 'info'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    pending: '待支付',
    paid: '已支付',
    failed: '失败',
    refunded: '已退款',
    cancelled: '已取消'
  }
  return texts[status] || status
}

const getAmountClass = (amount) => {
  return amount > 0 ? 'amount-positive' : 'amount-negative'
}

const getPaymentMethodText = (method) => {
  const texts = {
    alipay: '支付宝',
    wechat: '微信支付',
    balance: '余额抵扣',
    admin: '管理员充值'
  }
  return texts[method] || method || '-'
}

onMounted(() => {
  fetchOrders()
  fetchBalance()
})
</script>

<style scoped>
.orders-page {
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
  gap: 16px;
  margin-bottom: 24px;
}

.page-title {
  font-size: 22px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

/* 统计卡片 */
.stats-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.stat-icon.recharge {
  background: #f0f9ff;
  color: #1677ff;
}

.stat-icon.consume {
  background: #fff7ed;
  color: #fa8c16;
}

.stat-icon.balance {
  background: #f6ffed;
  color: #52c41a;
}

.stat-info {
  flex: 1;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 4px;
}

.stat-value {
  font-size: 26px;
  font-weight: 700;
  color: #303133;
}

/* 筛选栏 */
.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

/* 订单列表 */
.orders-list {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.amount-positive {
  color: #67c23a;
  font-weight: 500;
}

.amount-negative {
  color: #f56c6c;
  font-weight: 500;
}

.pagination {
  margin-top: 24px;
  display: flex;
  justify-content: flex-end;
}

/* 详情弹窗 */
.order-detail {
  padding: 10px 0;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid #e4e7ed;
}

.detail-row:last-child {
  border-bottom: none;
}

.detail-label {
  color: #909399;
  font-size: 14px;
}

.detail-value {
  color: #303133;
  font-size: 14px;
  font-weight: 500;
}

.detail-value.amount {
  font-size: 18px;
}

@media (max-width: 768px) {
  .stats-cards {
    grid-template-columns: 1fr;
  }

  .filter-bar {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
}
</style>
