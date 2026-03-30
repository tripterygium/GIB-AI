<template>
  <nav class="navbar">
    <div class="nav-container">
      <router-link to="/" class="logo">
        <div class="logo-box">
          <div class="logo-cube cube-1"></div>
          <div class="logo-cube cube-2"></div>
          <div class="logo-cube cube-3"></div>
        </div>
        <span class="logo-text">匠心妙想</span>
      </router-link>
      
      <div class="nav-links">
        <router-link to="/" class="nav-link">首页</router-link>
        <router-link v-if="userStore.isLoggedIn" to="/modules" class="nav-link">功能模块</router-link>
        <router-link v-if="userStore.isLoggedIn" to="/compare" class="nav-link">方案对比</router-link>
        <router-link v-if="userStore.isLoggedIn" to="/recharge" class="nav-link">
          <el-icon><Wallet /></el-icon> 充值
        </router-link>
        <router-link v-if="userStore.isLoggedIn" to="/history" class="nav-link">
          <el-icon><Clock /></el-icon> 历史
        </router-link>
      </div>
      
      <div class="nav-right">
        <template v-if="userStore.isLoggedIn">
          <span class="balance">
            <el-icon><Wallet /></el-icon>
            ¥{{ userStore.user?.balance?.toFixed(2) || '0.00' }}
          </span>
          <el-dropdown>
            <span class="user-menu">
              <el-icon><User /></el-icon>
              {{ userStore.username }}
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="$router.push('/profile')">
                  <el-icon><User /></el-icon>个人中心
                </el-dropdown-item>
                <el-dropdown-item @click="$router.push('/recharge')">
                  <el-icon><Wallet /></el-icon>账户充值
                </el-dropdown-item>
                <el-dropdown-item @click="$router.push('/orders')">
                  <el-icon><List /></el-icon>账单明细
                </el-dropdown-item>
                <el-dropdown-item @click="$router.push('/history')">
                  <el-icon><Clock /></el-icon>历史记录
                </el-dropdown-item>
                <el-dropdown-item @click="$router.push('/compare')">
                  <el-icon><ScaleToOriginal /></el-icon>方案对比
                </el-dropdown-item>
                <el-dropdown-item @click="$router.push('/modules')">
                  <el-icon><Grid /></el-icon>我的方案
                </el-dropdown-item>
                <el-dropdown-item divided @click="handleLogout">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <router-link to="/login" class="nav-link">登录</router-link>
          <router-link to="/register" class="nav-link btn-register">注册</router-link>
        </template>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { useUserStore } from '../stores/user'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Grid, ArrowDown, Wallet, Clock, List, ScaleToOriginal } from '@element-plus/icons-vue'

const userStore = useUserStore()
const router = useRouter()

const handleLogout = () => {
  userStore.logout()
  ElMessage.success('已退出登录')
  router.push('/')
}
</script>

<style scoped>
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  z-index: 1000;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
  color: #303133;
  font-size: 20px;
  font-weight: 600;
}

.logo-box {
  display: flex;
  align-items: flex-end;
  gap: 2px;
  height: 28px;
}

.logo-cube {
  background: linear-gradient(135deg, #00d4c8 0%, #00a89e 100%);
  border-radius: 2px;
}

.cube-1 {
  width: 14px;
  height: 28px;
}

.cube-2 {
  width: 10px;
  height: 20px;
}

.cube-3 {
  width: 6px;
  height: 12px;
}

.logo-text {
  font-size: 20px;
  font-weight: 700;
  color: #00a89e;
  letter-spacing: 1px;
}

.nav-links {
  display: flex;
  gap: 32px;
}

.nav-link {
  text-decoration: none;
  color: #606266;
  font-size: 15px;
  transition: color 0.3s;
}

.nav-link:hover {
  color: #00a89e;
}

.nav-link.router-link-active {
  color: #00a89e;
  font-weight: 500;
}

.btn-register {
  background: linear-gradient(135deg, #00d4c8 0%, #00a89e 100%);
  color: white !important;
  padding: 8px 20px;
  border-radius: 4px;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 24px;
}

.balance {
  display: flex;
  align-items: center;
  gap: 4px;
  color: #00a89e;
  font-weight: 500;
}

.user-menu {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  color: #303133;
  font-size: 14px;
}

.user-menu:hover {
  color: #00a89e;
}

@media (max-width: 768px) {
  .nav-links {
    display: none;
  }
  
  .balance {
    display: none;
  }
}
</style>
