import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomePage.vue'),
    meta: { title: '首页', keepAlive: true }
  },
  {
    path: '/exam/:id',
    name: 'ExamDetail',
    component: () => import('@/views/ExamDetail.vue'),
    meta: { title: '试卷详情' }
  },
  {
    path: '/exam/:id/answer',
    name: 'AnswerPage',
    component: () => import('@/views/AnswerPage.vue'),
    meta: { title: '答题', requiresAuth: true }
  },
  {
    path: '/result/:id',
    name: 'ResultPage',
    component: () => import('@/views/ResultPage.vue'),
    meta: { title: '答题结果', requiresAuth: true }
  },
  {
    path: '/ranking/:id',
    name: 'RankingPage',
    component: () => import('@/views/RankingPage.vue'),
    meta: { title: '排名' }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginPage.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/RegisterPage.vue'),
    meta: { title: '注册' }
  },
  {
    path: '/mine',
    name: 'Mine',
    component: () => import('@/views/MinePage.vue'),
    meta: { title: '我的', requiresAuth: true }
  },
  {
    path: '/records',
    name: 'Records',
    component: () => import('@/views/RecordsPage.vue'),
    meta: { title: '答题记录', requiresAuth: true }
  },
  {
    path: '/wrong-questions',
    name: 'WrongQuestions',
    component: () => import('@/views/WrongQuestionsPage.vue'),
    meta: { title: '错题本', requiresAuth: true }
  },
  {
    path: '/favorite-questions',
    name: 'FavoriteQuestions',
    component: () => import('@/views/FavoriteQuestionsPage.vue'),
    meta: { title: '收藏题目', requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title || '在线答题系统'

  if (to.meta.requiresAuth) {
    const userStore = useUserStore()
    if (!userStore.token) {
      next({
        path: '/login',
        query: { redirect: to.fullPath }
      })
      return
    }
  }

  next()
})

export default router
