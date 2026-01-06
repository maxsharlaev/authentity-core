import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import './style.css'
import App from './App.vue'
import routes, { setupRouterGuard } from './router'

const router = createRouter({
  history: createWebHistory(),
  routes,
})

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)

// Initialize auth store before setting up guards
const { useAuthStore } = await import('./stores/auth')
const authStore = useAuthStore(pinia)
authStore.initializeAuth()

// Setup route guards after pinia and auth store are initialized
setupRouterGuard(router, authStore)

app.use(router)
app.mount('#app')
