<template>
  <div class="p-8">
    <div class="mb-6">
      <button
        @click="$router.back()"
        class="flex items-center text-blue-600 hover:text-blue-800 mb-4"
      >
        <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path>
        </svg>
        Back to Groups
      </button>

      <div class="flex justify-between items-start gap-4">
        <div class="flex-1 min-w-0">
          <h1 class="text-3xl font-bold text-gray-900">{{ group?.name }}</h1>
          <div class="mt-6 grid grid-cols-1 md:grid-cols-2 gap-3">
            <!-- Group ID -->
            <div class="border-2 border-blue-300 bg-blue-50 rounded-lg p-3 shadow-sm">
              <div class="flex items-center justify-between">
                <div class="flex-1">
                  <div class="flex items-center gap-2 mb-1">
                    <svg class="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"></path>
                    </svg>
                    <p class="text-sm font-semibold text-blue-900">Group ID</p>
                  </div>
                  <p class="font-mono text-sm text-gray-800 break-all">{{ group?.ID }}</p>
                </div>
                <button
                  @click="copyToClipboard(group?.ID || '', 'groupId')"
                  class="relative ml-3 inline-flex items-center justify-center p-2 text-blue-600 hover:text-blue-700 hover:bg-blue-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-colors"
                  :title="copiedTooltip === 'groupId' ? 'Copied!' : 'Copy ID'"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
                  </svg>
                  <span
                    v-if="copiedTooltip === 'groupId'"
                    class="absolute -top-10 left-1/2 transform -translate-x-1/2 px-2 py-1 text-xs font-medium text-white bg-gray-800 rounded shadow-lg whitespace-nowrap z-10"
                  >
                    Copied!
                  </span>
                </button>
              </div>
            </div>

            <!-- Created Date -->
            <div class="border-2 border-green-300 bg-green-50 rounded-lg p-3 shadow-sm">
              <div class="flex items-center gap-2 mb-1">
                <svg class="w-4 h-4 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"></path>
                </svg>
                <p class="text-sm font-semibold text-green-900">Created</p>
              </div>
              <p class="text-sm text-gray-800">{{ formatDate(group?.created_at) }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Tabs -->
    <div class="mb-6">
      <nav class="flex space-x-8">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          @click="activeTab = tab.id"
          :class="[
            'py-2 px-1 border-b-2 font-medium text-sm',
            activeTab === tab.id
              ? 'border-blue-500 text-blue-600'
              : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
          ]"
        >
          {{ tab.name }}
        </button>
      </nav>
    </div>

    <!-- Tab Content -->
    <div class="card">
      <!-- Users Tab -->
      <div v-if="activeTab === 'users'">
        <h3 class="text-lg font-medium text-gray-900 mb-4">Group Users</h3>

        <div v-if="isLoadingUsers" class="flex justify-center py-8">
          <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
        </div>

        <div v-else-if="users.length === 0" class="text-center py-8 text-gray-500">
          No users in this group
        </div>

        <div v-else class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Name</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Type</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Project</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Created</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-for="user in users" :key="user.ID">
                <td class="px-6 py-4 whitespace-nowrap">
                  <div class="text-sm font-medium text-gray-900">{{ user.name }}</div>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span
                    :class="[
                      'px-2 inline-flex text-xs leading-5 font-semibold rounded-full',
                      !user.project_id
                        ? 'bg-red-100 text-red-800'
                        : 'bg-green-100 text-green-800'
                    ]"
                  >
                    {{ !user.project_id ? 'Zero User' : 'Project User' }}
                  </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  <router-link
                    v-if="user.project_title"
                    :to="`/projects/${user.project_id}`"
                    class="text-blue-600 hover:text-blue-800 hover:underline"
                  >
                    {{ user.project_title }}
                  </router-link>
                  <span v-else-if="user.project_id" class="text-gray-500">{{ user.project_id }}</span>
                  <span v-else class="text-gray-400">N/A</span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span
                    :class="[
                      'px-2 inline-flex text-xs leading-5 font-semibold rounded-full',
                      user.active !== false
                        ? 'bg-green-100 text-green-800'
                        : 'bg-red-100 text-red-800'
                    ]"
                  >
                    {{ user.active !== false ? 'Active' : 'Inactive' }}
                  </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {{ formatDate(user.created_at) }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                  <router-link
                    :to="`/users/${user.ID}`"
                    class="text-blue-600 hover:text-blue-900"
                  >
                    View
                  </router-link>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Permissions Tab -->
      <div v-if="activeTab === 'permissions'">
        <h3 class="text-lg font-medium text-gray-900 mb-4">Group Permissions</h3>

        <div v-if="isLoadingPermissions" class="flex justify-center py-8">
          <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
        </div>

        <div v-else-if="permissions.length === 0" class="text-center py-8 text-gray-500">
          No permissions found
        </div>

        <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div
            v-for="permission in permissions"
            :key="permission.ID"
            class="border rounded-lg p-4 hover:shadow-md transition-shadow"
          >
            <div class="flex justify-between items-start mb-2">
              <div class="flex-1">
                <h4 class="font-medium text-gray-900">{{ permission.entity_title || permission.entity_id }}</h4>
                <p class="text-sm text-gray-500">Item ID: {{ permission.item_id || 'N/A' }}</p>
                <p class="text-sm text-gray-500">Permissions: {{ permission.permissions }}</p>
                <router-link
                  v-if="permission.entity_id"
                  :to="`/external-objects/${group?.project_id}/${permission.entity_id}`"
                  class="text-sm text-blue-600 hover:text-blue-800 hover:underline mt-2 inline-block"
                >
                  View Entity
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { groupApi } from '../api/models/group'
import { permissionApi } from '../api/models/permission'
import type { UserGroup } from '../types'
import type { User } from '../types'
import type { Permission } from '../types'

const route = useRoute()

const group = ref<UserGroup | null>(null)
const users = ref<User[]>([])
const permissions = ref<Permission[]>([])
const isLoadingUsers = ref(false)
const isLoadingPermissions = ref(false)
const copiedTooltip = ref<string | null>(null)
const activeTab = ref('users')

const tabs = [
  { id: 'users', name: 'Users' },
  { id: 'permissions', name: 'Permissions' }
]

const loadGroup = async () => {
  const projectId = route.params.projectId as string
  const groupId = route.params.groupId as string

  try {
    group.value = await groupApi.get(projectId, groupId)
  } catch (error) {
    console.error('Failed to load group:', error)
  }
}

const loadUsers = async () => {
  if (!group.value) return
  
  isLoadingUsers.value = true
  try {
    const projectId = group.value.project_id
    const groupId = group.value.ID
    
    users.value = await groupApi.getUsers(projectId, groupId)
  } catch (error) {
    console.error('Failed to load users:', error)
  } finally {
    isLoadingUsers.value = false
  }
}

const loadPermissions = async () => {
  if (!group.value) return
  
  isLoadingPermissions.value = true
  try {
    const projectId = group.value.project_id
    const groupId = group.value.ID
    
    // Load group permissions for this group
    const allPermissions = await permissionApi.getForProject(projectId, { 
      group_id: groupId,
      permission_type: 'group',
      limit: 1000 
    })
    permissions.value = allPermissions
  } catch (error) {
    console.error('Failed to load permissions:', error)
  } finally {
    isLoadingPermissions.value = false
  }
}

const copyToClipboard = async (text: string, type: string) => {
  try {
    await navigator.clipboard.writeText(text)
    copiedTooltip.value = type
    setTimeout(() => {
      copiedTooltip.value = null
    }, 2000)
  } catch (error) {
    console.error('Failed to copy to clipboard:', error)
  }
}

const formatDate = (date?: string) => {
  if (!date) return 'N/A'
  return new Date(date).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

watch(activeTab, (newTab) => {
  if (newTab === 'users' && users.value.length === 0) {
    loadUsers()
  } else if (newTab === 'permissions' && permissions.value.length === 0) {
    loadPermissions()
  }
})

onMounted(async () => {
  await loadGroup()
  if (activeTab.value === 'users') {
    await loadUsers()
  }
})
</script>


