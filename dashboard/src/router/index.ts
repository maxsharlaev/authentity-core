import { RouteRecordRaw } from 'vue-router'
import type { AuthStore } from '../stores/auth'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginView.vue'),
    meta: { requiresAuth: false },
  },
  {
    path: '/',
    component: () => import('../components/LayoutView.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Dashboard',
        component: () => import('../views/DashboardView.vue'),
      },
      {
        path: 'projects',
        name: 'Projects',
        component: () => import('../views/ProjectsView.vue'),
      },
      {
        path: 'projects/:id',
        name: 'ProjectDetail',
        component: () => import('../views/ProjectDetailView.vue'),
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('../views/UsersView.vue'),
      },
      {
        path: 'users/:id',
        name: 'UserDetail',
        component: () => import('../views/UserDetailView.vue'),
      },
      {
        path: 'groups',
        name: 'Groups',
        component: () => import('../views/GroupsView.vue'),
      },
      {
        path: 'groups/:projectId/:groupId',
        name: 'GroupDetail',
        component: () => import('../views/GroupDetailView.vue'),
      },
      {
        path: 'permissions',
        name: 'Permissions',
        component: () => import('../views/PermissionsView.vue'),
      },
      {
        path: 'user-permissions',
        name: 'UserPermissions',
        component: () => import('../views/UserPermissionsView.vue'),
      },
      {
        path: 'external-objects',
        name: 'ExternalObjects',
        component: () => import('../views/ExternalObjectsView.vue'),
      },
      {
        path: 'external-objects/:projectId/:objectId',
        name: 'ExternalObjectDetail',
        component: () => import('../views/ExternalObjectDetailView.vue'),
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('../views/NotFoundView.vue'),
  },
]

// Navigation guard
export function setupRouterGuard(router: any, authStore: AuthStore) {
  router.beforeEach((to: any, from: any, next: any) => {
    const requiresAuth = to.matched.some((record: any) => record.meta.requiresAuth !== false)
    const isAuthenticated = authStore.isAuthenticated

    if (requiresAuth && !isAuthenticated) {
      // User is not authenticated, redirect to login
      next('/login')
    } else if (to.path === '/login' && isAuthenticated) {
      // User is authenticated and trying to access login, redirect to dashboard
      next('/')
    } else {
      // Allow navigation
      next()
    }
  })
}

export default routes
