# 品牌营销AI工具 (Brand AI Marketing Tool)

基于 PRD 文档开发的 V1.0 MVP 版本，帮助新品牌从0到1落地的AI SaaS工具。

## 技术栈

- **前端**: Vue3 + Element Plus + Vite
- **后端**: Python FastAPI + SQLite
- **AI**: DeepSeek / 通义千问 (支持Mock模式)

## 功能特性

### V1.0 MVP 已实现
- ✅ 用户注册/登录 (JWT认证)
- ✅ 品牌定位模块的交互式问答 (13个问题)
- ✅ AI生成3版差异化方案 (保守型/创新型/成本优化型)
- ✅ 方案对比展示
- ✅ 方案导出 (Markdown格式)
- ✅ 响应式UI设计

### 后续迭代计划
- [ ] 充值付费系统
- [ ] 剩余9大模块 (Idea验证、产品规划、定价策略等)
- [ ] 历史记录管理
- [ ] PDF/Word导出
- [ ] DeepSeek API接入

## 快速开始

### 1. 配置 AI API Key

```bash
cd backend

# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入你的 API Key
# 推荐使用 Kimi: https://platform.moonshot.cn/
```

在 `.env` 文件中配置：
```env
DEFAULT_AI_MODEL=kimi
KIMI_API_KEY=your-kimi-api-key-here
```

### 2. 启动后端

```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

后端将运行在 http://localhost:8000

API文档: http://localhost:8000/docs

### 3. 启动前端

```bash
cd frontend
npm run dev
```

前端将运行在 http://localhost:5173

### 4. 使用

1. 打开 http://localhost:5173
2. 注册账户
3. 进入"功能模块"页面
4. 选择"品牌定位"模块
5. 完成问答，生成方案

## 项目结构

```
.
├── backend/
│   ├── app/
│   │   ├── api/           # API路由
│   │   ├── core/          # 核心配置(数据库、安全)
│   │   ├── models/        # 数据模型
│   │   ├── services/      # 业务逻辑(AI服务、问卷服务)
│   │   └── main.py        # 应用入口
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/           # API封装
│   │   ├── components/    # 组件
│   │   ├── stores/        # Pinia状态管理
│   │   ├── views/         # 页面视图
│   │   └── router/        # 路由配置
│   └── package.json
└── README.md
```

## AI方案生成

当前使用Mock数据生成方案。如需接入真实AI：

1. 申请 DeepSeek API Key: https://platform.deepseek.com
2. 在 `backend/.env` 文件中配置:
   ```
   DEEPSEEK_API_KEY=your-api-key
   ```

## 开发计划

| 版本 | 功能 | 状态 |
|------|------|------|
| V1.0 | 用户体系 + 品牌定位模块 | ✅ 已完成 |
| V2.0 | 10大模块全覆盖 | 🚧 待开发 |
| V3.0 | 历史记录、团队协作 | 📋 规划中 |
| V4.0 | 行业模板、第三方对接 | 📋 规划中 |

## 联系方式

如有问题或建议，欢迎反馈！
