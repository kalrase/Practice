import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginPage.vue')
  },
  {
    path: '/',
    component: () => import('../components/AppLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/DashboardPage.vue'),
        meta: { title: '仪表盘', icon: 'DataBoard' }
      },
      {
        path: 'questions',
        name: 'Questions',
        component: () => import('../views/QuestionList.vue'),
        meta: { title: '题库管理', icon: 'Document' }
      },
      {
        path: 'questions/import',
        name: 'QuestionImport',
        component: () => import('../views/QuestionImport.vue'),
        meta: { title: '导入题库', icon: 'Upload' }
      },
      {
        path: 'exams',
        name: 'Exams',
        component: () => import('../views/ExamList.vue'),
        meta: { title: '试卷管理', icon: 'Files' }
      },
      {
        path: 'exams/create',
        name: 'ExamCreate',
        component: () => import('../views/ExamForm.vue'),
        meta: { title: '创建试卷', icon: 'Plus' }
      },
      {
        path: 'exams/:id',
        name: 'ExamDetail',
        component: () => import('../views/ExamDetail.vue'),
        meta: { title: '试卷详情', icon: 'View' }
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('../views/UserList.vue'),
        meta: { title: '用户管理', icon: 'User' }
      },
      {
        path: 'stats',
        name: 'Stats',
        component: () => import('../views/StatsPage.vue'),
        meta: { title: '统计分析', icon: 'TrendCharts' }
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
  const token = localStorage.getItem('admin_token')
  if (to.path !== '/login' && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
