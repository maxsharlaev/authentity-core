<template>
  <div class="p-8">
    <div class="mb-8">
      <h1 class="text-3xl font-bold text-gray-900">Dashboard</h1>
      <p class="mt-2 text-gray-600">Welcome to AuthentityCore Admin Dashboard</p>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <div class="card">
        <div class="flex items-center">
          <div class="p-2 bg-blue-100 rounded-lg">
            <ProjectsIcon class="w-6 h-6 text-blue-600" />
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Projects</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.projects }}</p>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center">
          <div class="p-2 bg-green-100 rounded-lg">
            <UsersIcon class="w-6 h-6 text-green-600" />
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Users</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.users }}</p>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center">
          <div class="p-2 bg-purple-100 rounded-lg">
            <GroupsIcon class="w-6 h-6 text-purple-600" />
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Groups</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.groups }}</p>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center">
          <div class="p-2 bg-orange-100 rounded-lg">
            <PermissionsIcon class="w-6 h-6 text-orange-600" />
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Permissions</p>
            <p class="text-2xl font-semibold text-gray-900">{{ stats.permissions }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Activity -->
    <div class="card">
      <h3 class="text-lg font-medium text-gray-900 mb-4">Recent Activity</h3>
      <div v-if="isLoading" class="flex justify-center py-8">
        <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      </div>
      <div v-else-if="recentActivity.length === 0" class="text-center py-8 text-gray-500">
        No recent activity
      </div>
      <div v-else class="space-y-4">
        <div
          v-for="activity in recentActivity"
          :key="activity.id"
          class="flex items-center justify-between py-3 border-b border-gray-200 last:border-b-0"
        >
          <div class="flex items-center">
            <div class="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
              <svg class="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path>
              </svg>
            </div>
            <div class="ml-3">
              <p class="text-sm font-medium text-gray-900">{{ activity.action }}</p>
              <p class="text-xs text-gray-500">{{ activity.entity }}</p>
            </div>
          </div>
          <span class="text-xs text-gray-500">{{ formatDate(activity.created_at) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { projectApi, userApi, groupApi, permissionApi, authApi } from '../api/models'
import { useAuthStore } from '../stores/auth'
import { ProjectsIcon, UsersIcon, GroupsIcon, PermissionsIcon } from '../components/icons'

interface Stats {
  projects: number
  users: number
  groups: number
  permissions: number
}

interface Activity {
  id: string
  action: string
  entity: string
  created_at: string
}

const stats = ref<Stats>({
  projects: 0,
  users: 0,
  groups: 0,
  permissions: 0,
})

const recentActivity = ref<Activity[]>([])
const isLoading = ref(false)

const authStore = useAuthStore()

const loadStats = async () => {
  try {
    if (authStore.isMasterAdmin) {
      // Master admin: load ALL data
      const [allProjects, allUsers] = await Promise.all([
        authApi.getAllProjects(),
        authApi.getAllUsers(),
      ])

      stats.value.projects = allProjects.length
      stats.value.users = allUsers.length

      // Load real group and permission counts for all projects
      let totalGroups = 0
      let totalGroupPermissions = 0
      
      for (const project of allProjects) {
        try {
          const [groupsData, groupPermissionsData] = await Promise.all([
            projectApi.getGroups(project.ID).catch(() => []),
            projectApi.getGroupPermissions(project.ID).catch(() => []),
          ])
          
          totalGroups += groupsData.length
          // Count only group permissions (already filtered by getGroupPermissions)
          totalGroupPermissions += groupPermissionsData.length
        } catch (error) {
          console.error(`Failed to load data for project ${project.ID}:`, error)
        }
      }

      stats.value.groups = totalGroups
      stats.value.permissions = totalGroupPermissions

      // Sample recent activity for master admin
      recentActivity.value = [
        {
          id: '1',
          action: 'Created project',
          entity: 'System Project',
          created_at: new Date().toISOString(),
        },
        {
          id: '2',
          action: 'Created zero-user',
          entity: 'admin',
          created_at: new Date(Date.now() - 3600000).toISOString(),
        },
        {
          id: '3',
          action: 'Rotated project secret',
          entity: 'Analytics Dashboard',
          created_at: new Date(Date.now() - 7200000).toISOString(),
        },
        {
          id: '4',
          action: 'Assigned user to project',
          entity: 'john.doe → E-Commerce',
          created_at: new Date(Date.now() - 10800000).toISOString(),
        },
      ]
    } else {
      // Regular user: load only accessible data
      const [projects, users] = await Promise.all([
        projectApi.list({ limit: 1000 }),
        userApi.listAll(),
      ])

      stats.value.projects = projects.total
      stats.value.users = users.length

      // Load real group and permission counts for accessible projects
      let totalGroups = 0
      let totalGroupPermissions = 0
      
      for (const project of projects.items) {
        try {
          const [groupsData, groupPermissionsData] = await Promise.all([
            projectApi.getGroups(project.ID).catch(() => []),
            projectApi.getGroupPermissions(project.ID).catch(() => []),
          ])
          
          totalGroups += groupsData.length
          // Count only group permissions (already filtered by getGroupPermissions)
          totalGroupPermissions += groupPermissionsData.length
        } catch (error) {
          console.error(`Failed to load data for project ${project.ID}:`, error)
        }
      }

      stats.value.groups = totalGroups
      stats.value.permissions = totalGroupPermissions

      // Sample recent activity
      recentActivity.value = [
        {
          id: '1',
          action: 'Created project',
          entity: 'My Project',
          created_at: new Date().toISOString(),
        },
        {
          id: '2',
          action: 'Added user',
          entity: 'john.doe',
          created_at: new Date(Date.now() - 3600000).toISOString(),
        },
        {
          id: '3',
          action: 'Created group',
          entity: 'Developers',
          created_at: new Date(Date.now() - 7200000).toISOString(),
        },
      ]
    }
  } catch (error) {
    console.error('Failed to load stats:', error)
  }
}

const formatDate = (dateString: string) => {
  const date = new Date(dateString)
  return date.toLocaleString()
}

onMounted(() => {
  loadStats()
})
</script>
