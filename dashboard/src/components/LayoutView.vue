<template>
  <div class="flex h-screen bg-gray-50">
    <!-- Sidebar -->
    <div class="w-64 bg-white shadow-lg">
      <div class="flex flex-col h-full">
        <!-- Logo -->
        <div class="flex items-center justify-center h-16 px-4 bg-blue-600">
          <h1 class="text-xl font-bold text-white">AuthentityCore</h1>
        </div>

        <!-- Navigation -->
        <nav class="flex-1 px-4 py-6 space-y-2">
          <router-link
            to="/"
            class="flex items-center px-4 py-2 text-gray-700 rounded-lg hover:bg-gray-100 transition-colors"
            :class="{ 'bg-blue-100 text-blue-700': $route.name === 'Dashboard' }"
          >
            <DashboardIcon class="w-5 h-5 mr-3" />
            Dashboard
          </router-link>

          <router-link
            to="/projects"
            class="flex items-center px-4 py-2 text-gray-700 rounded-lg hover:bg-gray-100 transition-colors"
            :class="{ 'bg-blue-100 text-blue-700': $route.name === 'Projects' }"
          >
            <ProjectsIcon class="w-5 h-5 mr-3" />
            Projects
          </router-link>

          <router-link
            to="/users"
            class="flex items-center px-4 py-2 text-gray-700 rounded-lg hover:bg-gray-100 transition-colors"
            :class="{ 'bg-blue-100 text-blue-700': $route.name === 'Users' }"
          >
            <UsersIcon class="w-5 h-5 mr-3" />
            Users
          </router-link>

          <router-link
            to="/groups"
            class="flex items-center px-4 py-2 text-gray-700 rounded-lg hover:bg-gray-100 transition-colors"
            :class="{ 'bg-blue-100 text-blue-700': $route.name === 'Groups' }"
          >
            <GroupsIcon class="w-5 h-5 mr-3" />
            Groups
          </router-link>

          <router-link
            to="/permissions"
            class="flex items-center px-4 py-2 text-gray-700 rounded-lg hover:bg-gray-100 transition-colors"
            :class="{ 'bg-blue-100 text-blue-700': $route.name === 'Permissions' }"
          >
            <PermissionsIcon class="w-5 h-5 mr-3" />
            Permissions
          </router-link>

          <router-link
            to="/user-permissions"
            class="flex items-center px-4 py-2 text-gray-700 rounded-lg hover:bg-gray-100 transition-colors"
            :class="{ 'bg-blue-100 text-blue-700': $route.name === 'UserPermissions' }"
          >
            <PermissionsIcon class="w-5 h-5 mr-3" />
            User Permissions
          </router-link>

          <router-link
            to="/external-objects"
            class="flex items-center px-4 py-2 text-gray-700 rounded-lg hover:bg-gray-100 transition-colors"
            :class="{ 'bg-blue-100 text-blue-700': $route.name === 'ExternalObjects' }"
          >
            <ExternalObjectsIcon class="w-5 h-5 mr-3" />
            External Objects
          </router-link>
        </nav>

        <!-- User info and logout -->
        <div class="p-4 border-t">
          <div class="flex items-center justify-between">
            <div class="flex items-center">
              <div class="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center text-white text-sm font-medium">
                {{ userInitials }}
              </div>
              <div class="ml-3">
                <p class="text-sm font-medium text-gray-900">{{ authStore.user?.name }}</p>
                <p class="text-xs text-gray-500">
                  <span v-if="authStore.isMasterAdmin" class="text-red-600 font-medium">
                    ⚡ Master Administrator
                  </span>
                  <span v-else>
                    {{ authStore.user?.is_zero_user ? 'Zero User' : 'Project User' }}
                  </span>
                </p>
              </div>
            </div>
            <button
              @click="handleLogout"
              class="p-1 text-gray-400 hover:text-gray-600 transition-colors"
              title="Logout"
            >
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"></path>
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Main content -->
    <div class="flex-1 flex flex-col overflow-hidden">
      <main class="flex-1 overflow-y-auto">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'
import {
  DashboardIcon,
  ProjectsIcon,
  UsersIcon,
  GroupsIcon,
  PermissionsIcon,
  ExternalObjectsIcon,
} from './icons'

const authStore = useAuthStore()
const router = useRouter()

const userInitials = computed(() => {
  if (!authStore.user?.name) return 'U'
  return authStore.user.name.charAt(0).toUpperCase()
})

// Check authentication on mount
onMounted(() => {
  if (!authStore.isAuthenticated) {
    router.push('/login')
  }
})

const handleLogout = async () => {
  try {
    await authStore.logout()
    router.push('/login')
  } catch (error) {
    console.error('Logout error:', error)
    // Force logout even if API call fails
    authStore.clearAuth()
    router.push('/login')
  }
}
</script>
