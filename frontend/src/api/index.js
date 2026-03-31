import axios from 'axios'

// 创建axios实例
const api = axios.create({
  baseURL: '',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// 认证相关
export const authApi = {
  login: (credentials) => api.post('/api/auth/login', credentials),
  register: (data) => api.post('/api/auth/register', data),
  getMe: () => api.get('/api/auth/me')
}

// 模块相关
export const moduleApi = {
  getList: () => api.get('/api/modules'),
  getDetail: (id) => api.get(`/api/modules/${id}`)
}

// 问卷相关
export const questionnaireApi = {
  create: (data) => api.post('/api/questionnaires', data),
  getList: (params = {}) => api.get('/api/questionnaires', { params }),
  getDetail: (id) => api.get(`/api/questionnaires/${id}`),
  delete: (id) => api.delete(`/api/questionnaires/${id}`),
  saveAnswers: (id, answers) => api.put(`/api/questionnaires/${id}/answers`, { answers }),
  submit: (id, model = null) => api.post(`/api/questionnaires/${id}/submit`, { model }),
  getSolutions: (id) => api.get(`/api/questionnaires/${id}/solutions`),
  getAllSolutions: (params = {}) => api.get('/api/questionnaires/solutions', { params }),
  getSolutionDetail: (id) => api.get(`/api/questionnaires/solutions/${id}`),
  toggleFavorite: (id) => api.put(`/api/questionnaires/solutions/${id}/favorite`),
  exportSolution: (id) => `/api/questionnaires/solutions/${id}/export`
}

// 支付相关
export const paymentApi = {
  recharge: (amount, paymentMethod = 'alipay') => api.post('/api/payment/recharge', { amount, payment_method: paymentMethod }),
  getBalance: () => api.get('/api/payment/balance'),
  getOrders: (params = {}) => api.get('/api/payment/orders', { params }),
  getBalanceLogs: (params = {}) => api.get('/api/payment/balance-logs', { params }),
  getOrderDetail: (orderNo) => api.get(`/api/payment/orders/${orderNo}`)
}

export default api
