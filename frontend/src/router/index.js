import { createRouter, createWebHistory } from 'vue-router'
import LandingView from '../views/LandingView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'LandingView',
      component: LandingView,
    },
    {
      path: '/login/:userType',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
    },
    {
      path: '/register/:userType',
      name: 'register',
      component: () => import('../views/RegisterView.vue'),
    },
    {
      path: '/Admin/dashboard',
      name: 'AdminDashboard',
      component: () => import('../views/AdminDashboard.vue'),
    },
    {
      path: '/Student/dashboard',
      name: 'StudentDashboard',
      component: () => import('../views/StudentDashboard.vue'),
    },
    {
      path: '/Company/dashboard',
      name: 'CompanyDashboard',
      component: () => import('../views/CompanyDashboard.vue'),
    }
    
  ],
})

export default router
