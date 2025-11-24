import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '首页' }
      },
      {
        path: 'companies',
        name: 'Companies',
        component: () => import('@/views/companies/List.vue'),
        meta: { title: '企业信息查询' }
      },
      {
        path: 'companies/:id',
        name: 'CompanyDetail',
        component: () => import('@/views/companies/Detail.vue'),
        meta: { title: '企业详情' }
      },
      {
        path: 'risk-assessment',
        name: 'RiskAssessment',
        component: () => import('@/views/risk/Assessment.vue'),
        meta: { title: '风险评估' }
      },
      {
        path: 'risk-reports',
        name: 'RiskReports',
        component: () => import('@/views/risk/Reports.vue'),
        meta: { title: '风险报告' }
      },
      {
        path: 'map',
        name: 'CompanyMap',
        component: () => import('@/views/map/Index.vue'),
        meta: { title: '企业地图' }
      },
      {
        path: 'statistics',
        name: 'Statistics',
        component: () => import('@/views/statistics/Index.vue'),
        meta: { title: '数据统计' }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/Profile.vue'),
        meta: { title: '个人信息' }
      },
      {
        path: 'ai-analysis',
        name: 'AIAnalysis',
        component: () => import('@/views/ai/Analysis.vue'),
        meta: { title: 'AI智能分析' }
      },
      // 管理员功能
      {
        path: 'users',
        name: 'UserManagement',
        component: () => import('@/views/admin/Users.vue'),
        meta: { title: '用户管理', requiresAdmin: true }
      },
      {
        path: 'permissions',
        name: 'PermissionManagement',
        component: () => import('@/views/admin/Permissions.vue'),
        meta: { title: '权限管理', requiresAdmin: true }
      },
      {
        path: 'data-import',
        name: 'DataImport',
        component: () => import('@/views/admin/DataImport.vue'),
        meta: { title: '数据导入', requiresAdmin: true }
      },
      {
        path: 'ai-records',
        name: 'AIRecords',
        component: () => import('@/views/admin/AIRecords.vue'),
        meta: { title: 'AI分析记录', requiresAdmin: true }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  if (to.meta.requiresAuth !== false && !userStore.token) {
    next('/login')
  } else if (to.meta.requiresAdmin && userStore.user?.role !== 'admin') {
    next('/')
  } else {
    next()
  }
})

export default router
