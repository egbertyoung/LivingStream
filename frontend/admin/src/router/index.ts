import { createRouter, createWebHashHistory } from 'vue-router'
import Layout from '../layout/index.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {
      path: '/',
      component: Layout,
      redirect: '/dashboard',
      children: [
        {
          path: 'dashboard',
          component: () => import('../views/dashboard/index.vue'),
          meta: { title: '数据仪表盘', icon: 'DataAnalysis' }
        },
        {
          path: 'anchor',
          component: () => import('../views/anchor/index.vue'),
          meta: { title: '主播管理', icon: 'User' }
        },
        {
          path: 'vps',
          component: () => import('../views/vps/index.vue'),
          meta: { title: 'VPS节点管理', icon: 'Cpu' }
        },
        {
          path: 'task',
          component: () => import('../views/task/index.vue'),
          meta: { title: '任务追踪', icon: 'List' }
        },
        {
          path: 'risk',
          component: () => import('../views/risk/index.vue'),
          meta: { title: '风险管理', icon: 'Warning' }
        },
        {
          path: 'operation',
          component: () => import('../views/operation/index.vue'),
          meta: { title: '运营数据', icon: 'TrendCharts' }
        },
        {
          path: 'team',
          component: () => import('../views/team/index.vue'),
          meta: { title: '运营团队', icon: 'UserFilled' }
        },
        {
          path: 'settings',
          component: () => import('../views/settings/index.vue'),
          meta: { title: '系统设置', icon: 'Setting' }
        }
      ]
    },
    {
      path: '/login',
      component: () => import('../views/login/index.vue'),
      meta: { hidden: true }
    }
  ]
})

export default router
