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
        Back to External Objects
      </button>

      <div class="flex justify-between items-start gap-4">
        <div class="flex-1 min-w-0">
          <h1 class="text-3xl font-bold text-gray-900">{{ externalObject?.title }}</h1>
          <div class="mt-6 grid grid-cols-1 md:grid-cols-2 gap-3">
            <!-- External Object ID -->
            <div class="border-2 border-blue-300 bg-blue-50 rounded-lg p-3 shadow-sm">
              <div class="flex items-center justify-between">
                <div class="flex-1">
                  <div class="flex items-center gap-2 mb-1">
                    <svg class="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"></path>
                    </svg>
                    <p class="text-sm font-semibold text-blue-900">External Object ID</p>
                  </div>
                  <p class="font-mono text-sm text-gray-800 break-all">{{ externalObject?.ID }}</p>
                </div>
                <button
                  @click="copyToClipboard(externalObject?.ID || '', 'objectId')"
                  class="relative ml-3 inline-flex items-center justify-center p-2 text-blue-600 hover:text-blue-700 hover:bg-blue-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-colors"
                  :title="copiedTooltip === 'objectId' ? 'Copied!' : 'Copy ID'"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
                  </svg>
                  <span
                    v-if="copiedTooltip === 'objectId'"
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
              <p class="text-sm text-gray-800">{{ formatDate(externalObject?.created_at) }}</p>
            </div>
          </div>

          <!-- Project and Data Card -->
          <div class="mt-6 card">
            <div class="mb-4">
              <h3 class="text-lg font-medium text-gray-900 mb-2">Project</h3>
              <router-link
                v-if="externalObject?.project_title"
                :to="`/projects/${externalObject.project_id}`"
                class="text-blue-600 hover:text-blue-800 hover:underline"
              >
                {{ externalObject.project_title }}
              </router-link>
              <span v-else class="text-gray-500">{{ externalObject?.project_id }}</span>
            </div>
            <div>
              <h3 class="text-lg font-medium text-gray-900 mb-2">Content</h3>
              <pre class="bg-gray-50 p-4 rounded-lg text-sm text-gray-800 overflow-x-auto">{{ JSON.stringify(externalObject?.data || {}, null, 2) }}</pre>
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
          No group permissions found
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
                <p class="text-sm text-gray-500">
                  Group: 
                  <router-link
                    v-if="permission.group_id"
                    :to="`/projects/${externalObject?.project_id}?tab=groups`"
                    class="text-blue-600 hover:text-blue-800 hover:underline"
                  >
                    {{ permission.group_name || permission.group_id }}
                  </router-link>
                  <span v-else>{{ permission.group_name || permission.group_id }}</span>
                </p>
                <p class="text-sm text-gray-500">Item ID: {{ permission.item_id || 'N/A' }}</p>
                <p class="text-sm text-gray-500">Permissions: {{ permission.permissions }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- User Permissions Tab -->
      <div v-if="activeTab === 'user-permissions'">
        <h3 class="text-lg font-medium text-gray-900 mb-4">User Permissions</h3>

        <div v-if="isLoadingUserPermissions" class="flex justify-center py-8">
          <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
        </div>

        <div v-else-if="userPermissions.length === 0" class="text-center py-8 text-gray-500">
          No user permissions found
        </div>

        <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div
            v-for="permission in userPermissions"
            :key="permission.ID"
            class="border rounded-lg p-4 hover:shadow-md transition-shadow"
          >
            <div class="flex justify-between items-start mb-2">
              <div class="flex-1">
                <h4 class="font-medium text-gray-900">{{ permission.entity_title || permission.entity_id }}</h4>
                <p class="text-sm text-gray-500">
                  User: 
                  <router-link
                    v-if="permission.user_id"
                    :to="`/users/${permission.user_id}`"
                    class="text-blue-600 hover:text-blue-800 hover:underline"
                  >
                    {{ permission.user_name || permission.user_id }}
                  </router-link>
                  <span v-else>{{ permission.user_name || permission.user_id }}</span>
                </p>
                <p class="text-sm text-gray-500">Item ID: {{ permission.item_id || 'N/A' }}</p>
                <p class="text-sm text-gray-500">Permissions: {{ permission.permissions }}</p>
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
import { externalObjectApi } from '../api/models/external-object'
import { permissionApi } from '../api/models/permission'
import { userPermissionApi } from '../api/models/user-permission'
import type { ExternalObject } from '../types'
import type { Permission } from '../types'
import type { UserPermissions } from '../types'

const route = useRoute()

const externalObject = ref<ExternalObject | null>(null)
const permissions = ref<Permission[]>([])
const userPermissions = ref<UserPermissions[]>([])
const isLoadingPermissions = ref(false)
const isLoadingUserPermissions = ref(false)
const copiedTooltip = ref<string | null>(null)
const activeTab = ref('permissions')

const tabs = [
  { id: 'permissions', name: 'Permissions' },
  { id: 'user-permissions', name: 'User Permissions' }
]

const loadExternalObject = async () => {
  const projectId = route.params.projectId as string
  const objectId = route.params.objectId as string

  try {
    externalObject.value = await externalObjectApi.get(projectId, objectId)
  } catch (error) {
    console.error('Failed to load external object:', error)
  }
}

const loadPermissions = async () => {
  if (!externalObject.value) return
  
  isLoadingPermissions.value = true
  try {
    const projectId = externalObject.value.project_id
    const objectId = externalObject.value.ID
    
    // Load group permissions for this entity
    const allPermissions = await permissionApi.getForProject(projectId, { 
      entity_id: objectId,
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

const loadUserPermissions = async () => {
  if (!externalObject.value) return
  
  isLoadingUserPermissions.value = true
  try {
    const projectId = externalObject.value.project_id
    const objectId = externalObject.value.ID
    
    // Load user permissions for this entity - need to filter by entity_id
    const allUserPermissions = await userPermissionApi.getForProject(projectId, 0, 1000)
    userPermissions.value = allUserPermissions.filter(p => p.entity_id === objectId)
  } catch (error) {
    console.error('Failed to load user permissions:', error)
  } finally {
    isLoadingUserPermissions.value = false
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
  if (newTab === 'permissions' && permissions.value.length === 0) {
    loadPermissions()
  } else if (newTab === 'user-permissions' && userPermissions.value.length === 0) {
    loadUserPermissions()
  }
})

onMounted(async () => {
  await loadExternalObject()
  if (activeTab.value === 'permissions') {
    await loadPermissions()
  }
})
</script>

