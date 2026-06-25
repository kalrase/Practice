import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginPage.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/',
    component: () => import('@/layouts/AppLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/DashboardPage.vue'),
        meta: { title: '仪表盘', icon: 'Odometer' }
      },
      {
        path: 'questions',
        name: 'QuestionList',
        component: () => import('@/views/QuestionList.vue'),
        meta: { title: '题库管理', icon: 'Notebook' }
      },
      {
        path: 'questions/import',
        name: 'QuestionImport',
        component: () => import('@/views/QuestionImport.vue'),
        meta: { title: '导入题库', icon: 'Upload' }
      },
      {
        path: 'exams',
        name: 'ExamList',
        component: () => import('@/views/ExamList.vue'),
        meta: { title: '试卷管理', icon: 'Document' }
      },
      {
        path: 'exams/create',
        name: 'ExamCreate',
        component: () => import('@/views/ExamForm.vue'),
        meta: { title: '创建试卷', icon: 'EditPen' }
      },
      {
        path: 'exams/:id',
        name: 'ExamDetail',
        component: () => import('@/views/ExamDetail.vue'),
        meta: { title: '试卷详情', icon: 'Document' }
      },
      {
        path: 'users',
        name: 'UserList',
        component: () => import('@/views/UserList.vue'),
        meta: { title: '用户管理', icon: 'User' }
      },
      {
        path: 'users/:id',
        name: 'UserDetail',
        component: () => import('@/views/UserDetail.vue'),
        meta: { title: '用户详情', icon: 'User' }
      },
      {
        path: 'stats',
        name: 'Stats',
        component: () => import('@/views/StatsPage.vue'),
        meta: { title: '统计分析', icon: 'DataAnalysis' }
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/SettingsPage.vue'),
        meta: { title: '系统设置', icon: 'Setting' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 题库管理系统` : '题库管理系统'
  const token = localStorage.getItem('token')
  if (to.path !== '/login' && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
