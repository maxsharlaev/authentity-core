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
        Back to Users
      </button>

      <div class="flex justify-between items-start gap-4">
        <div class="flex-1 min-w-0">
          <h1 class="text-3xl font-bold text-gray-900">{{ user?.name }}</h1>
          <div class="mt-6 grid grid-cols-1 md:grid-cols-2 gap-3">
            <!-- User ID -->
            <div class="border-2 border-blue-300 bg-blue-50 rounded-lg p-3 shadow-sm">
              <div class="flex items-center justify-between">
                <div class="flex-1">
                  <div class="flex items-center gap-2 mb-1">
                    <svg class="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
                    </svg>
                    <p class="text-sm font-semibold text-blue-900">User ID</p>
                  </div>
                  <p class="font-mono text-sm text-gray-800 break-all">{{ user?.ID }}</p>
                </div>
                <button
                  @click="copyToClipboard(user?.ID || '', 'userId')"
                  class="relative ml-3 inline-flex items-center justify-center p-2 text-blue-600 hover:text-blue-700 hover:bg-blue-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-colors"
                  :title="copiedTooltip === 'userId' ? 'Copied!' : 'Copy ID'"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
                  </svg>
                  <span
                    v-if="copiedTooltip === 'userId'"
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
              <p class="text-sm text-gray-800">{{ formatDate(user?.created_at) }}</p>
            </div>
          </div>
        </div>
        <div class="flex space-x-2 flex-shrink-0">
          <button
            @click="editUser"
            class="btn whitespace-nowrap"
          >
            Edit User
          </button>
        </div>
      </div>
    </div>

    <!-- User Info -->
    <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
      <div class="card">
        <h3 class="text-lg font-medium text-gray-900 mb-4">User Information</h3>
        <dl class="space-y-3">
          <div>
            <dt class="text-sm font-medium text-gray-500">Type</dt>
            <dd class="mt-1">
              <span
                :class="[
                  'px-2 inline-flex text-xs leading-5 font-semibold rounded-full',
                  user?.is_zero_user
                    ? 'bg-red-100 text-red-800'
                    : 'bg-green-100 text-green-800'
                ]"
              >
                {{ user?.is_zero_user ? 'Zero User' : 'Project User' }}
              </span>
            </dd>
          </div>
          <div v-if="!user?.is_zero_user && user?.project_id">
            <dt class="text-sm font-medium text-gray-500">Project</dt>
            <dd class="mt-1">
              <router-link
                :to="`/projects/${user.project_id}`"
                class="text-sm text-blue-600 hover:text-blue-800 hover:underline"
              >
                {{ user.project_title || user.project_id }}
              </router-link>
            </dd>
          </div>
          <div v-if="user?.data">
            <dt class="text-sm font-medium text-gray-500">Data</dt>
            <dd class="mt-1">
              <pre class="text-xs bg-gray-50 p-2 rounded border overflow-auto max-h-40">{{ JSON.stringify(user.data, null, 2) }}</pre>
            </dd>
          </div>
        </dl>
      </div>

      <div class="card">
        <h3 class="text-lg font-medium text-gray-900 mb-4">Statistics</h3>
        <dl class="space-y-3">
          <div>
            <dt class="text-sm font-medium text-gray-500">Projects</dt>
            <dd class="mt-1 text-2xl font-semibold text-gray-900">{{ userProjects.length }}</dd>
          </div>
          <div>
            <dt class="text-sm font-medium text-gray-500">Permissions</dt>
            <dd class="mt-1 text-2xl font-semibold text-gray-900">{{ userPermissions.length }}</dd>
          </div>
          <div>
            <dt class="text-sm font-medium text-gray-500">Groups</dt>
            <dd class="mt-1 text-2xl font-semibold text-gray-900">{{ userGroups.length }}</dd>
          </div>
        </dl>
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
      <!-- Projects Tab -->
      <div v-if="activeTab === 'projects'">
        <h3 class="text-lg font-medium text-gray-900 mb-4">User Projects</h3>

        <div v-if="userProjects.length === 0" class="text-center py-8 text-gray-500">
          User is not assigned to any projects
        </div>

        <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div
            v-for="project in userProjects"
            :key="project.ID"
            class="border rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer"
            @click="viewProject(project.ID)"
          >
            <div class="flex items-start justify-between mb-2">
              <h4 class="font-medium text-gray-900">{{ project.title }}</h4>
              <span
                :class="[
                  'px-2 inline-flex text-xs leading-5 font-semibold rounded-full',
                  project.active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                ]"
              >
                {{ project.active ? 'Active' : 'Inactive' }}
              </span>
            </div>
            <p class="text-sm text-gray-500">ID: {{ project.ID }}</p>
          </div>
        </div>
      </div>

      <!-- Permissions Tab -->
      <div v-if="activeTab === 'permissions'">
        <h3 class="text-lg font-medium text-gray-900 mb-4">User Permissions</h3>

        <div v-if="userPermissions.length === 0" class="text-center py-8 text-gray-500">
          User has no permissions
        </div>

        <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div
            v-for="permission in userPermissions"
            :key="permission.ID"
            class="border rounded-lg p-4"
          >
            <h4 class="font-medium text-gray-900">{{ permission.entity_title || permission.entity_id }}</h4>
            <p class="text-sm text-gray-600">
              <span class="font-semibold">Permission:</span> {{ permission.permissions }}
            </p>
            <p v-if="permission.item_id" class="text-sm text-gray-600">
              <span class="font-semibold">Item ID:</span> {{ permission.item_id }}
            </p>
            <p class="text-xs text-gray-500 mt-2">
              Entity ID: {{ permission.entity_id }}
            </p>
          </div>
        </div>
      </div>

      <!-- Groups Tab -->
      <div v-if="activeTab === 'groups'">
        <h3 class="text-lg font-medium text-gray-900 mb-4">User Groups</h3>

        <div v-if="userGroups.length === 0" class="text-center py-8 text-gray-500">
          User is not in any groups
        </div>

        <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div
            v-for="group in userGroups"
            :key="group.ID"
            class="border rounded-lg p-4"
          >
            <h4 class="font-medium text-gray-900">{{ group.name }}</h4>
            <p v-if="group.description" class="text-sm text-gray-600">{{ group.description }}</p>
            <p class="text-xs text-gray-500 mt-2">
              Project: {{ group.project_title || group.project_id }}
            </p>
          </div>
        </div>
      </div>

      <!-- Ownership Tab -->
      <div v-if="activeTab === 'ownership'">
        <h3 class="text-lg font-medium text-gray-900 mb-4">Owned Projects</h3>

        <div v-if="ownedProjects.length === 0" class="text-center py-8 text-gray-500">
          User does not own any projects
        </div>

        <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div
            v-for="project in ownedProjects"
            :key="project.ID"
            class="border rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer"
            @click="viewProject(project.ID)"
          >
            <div class="flex items-start justify-between mb-2">
              <h4 class="font-medium text-gray-900">{{ project.title }}</h4>
              <span
                :class="[
                  'px-2 inline-flex text-xs leading-5 font-semibold rounded-full',
                  project.active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                ]"
              >
                {{ project.active ? 'Active' : 'Inactive' }}
              </span>
            </div>
            <p class="text-sm text-gray-500 mb-2">ID: {{ project.ID }}</p>
            <div class="grid grid-cols-2 gap-2 text-xs text-gray-600 mt-3">
              <div>
                <span class="font-semibold">Users:</span> {{ project.users_count || 0 }}
              </div>
              <div>
                <span class="font-semibold">Groups:</span> {{ project.groups_count || 0 }}
              </div>
              <div>
                <span class="font-semibold">Permissions:</span> {{ project.permissions_count || 0 }}
              </div>
              <div>
                <span class="font-semibold">User Perms:</span> {{ project.user_permissions_count || 0 }}
              </div>
            </div>
            <p class="text-xs text-gray-500 mt-2">
              Created: {{ formatDate(project.created_at) }}
            </p>
          </div>
        </div>
      </div>

      <!-- Tokens Tab -->
      <div v-if="activeTab === 'tokens'">
        <h3 class="text-lg font-medium text-gray-900 mb-4">User Tokens</h3>

        <div v-if="userTokens.length === 0" class="text-center py-8 text-gray-500">
          No tokens found for this user
        </div>

        <div v-else class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Token
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Project
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Created
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Expires
                </th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-for="token in userTokens" :key="token.ID" class="hover:bg-gray-50">
                <td class="px-6 py-4 whitespace-nowrap">
                  <code class="text-sm font-mono text-gray-900">{{ token.token.substring(0, 20) }}...</code>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <router-link
                    v-if="token.project_title"
                    :to="`/projects/${token.project_id}`"
                    class="text-sm text-blue-600 hover:text-blue-800 hover:underline"
                    @click.stop
                  >
                    {{ token.project_title }}
                  </router-link>
                  <span v-else class="text-sm text-gray-500">{{ token.project_id }}</span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {{ formatDate(token.created_at) }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {{ formatDate(token.expires_at) }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm">
                  <button
                    @click="copyToClipboard(token.token, `token-${token.ID}`)"
                    class="relative inline-flex items-center justify-center p-2 text-blue-600 hover:text-blue-700 hover:bg-blue-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-colors"
                    :title="copiedTooltip === `token-${token.ID}` ? 'Copied!' : 'Copy Token'"
                  >
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
                    </svg>
                    <span
                      v-if="copiedTooltip === `token-${token.ID}`"
                      class="absolute -top-10 left-1/2 transform -translate-x-1/2 px-2 py-1 text-xs font-medium text-white bg-gray-800 rounded shadow-lg whitespace-nowrap z-10"
                    >
                      Copied!
                    </span>
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Authorization Requests Tab -->
      <div v-if="activeTab === 'authorization-requests'">
        <h3 class="text-lg font-medium text-gray-900 mb-4">Authorization Requests</h3>

        <div v-if="isLoading" class="flex justify-center py-8">
          <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
        </div>
        <div v-else-if="userAuthorizationRequests.length === 0" class="text-center py-8 text-gray-500">
          No authorization requests found
        </div>
        <div v-else class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Verification ID</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Project</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Provider</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">2FA Status</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">IP Address</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Created</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Expires</th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-for="req in userAuthorizationRequests" :key="req.ID" class="hover:bg-gray-50">
                <td class="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-900">
                  {{ req.verification_id }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  <router-link
                    v-if="req.project_id"
                    :to="`/projects/${req.project_id}`"
                    class="text-blue-600 hover:text-blue-800 hover:underline"
                  >
                    {{ req.project_title || req.project_id }}
                  </router-link>
                  <span v-else class="text-gray-500">N/A</span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  <span class="px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">
                    {{ req.provider_type }}
                  </span>
                  <span v-if="req.provider_name" class="ml-2 text-xs text-gray-500">
                    ({{ req.provider_name }})
                  </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span class="px-2 py-1 text-xs font-semibold rounded-full"
                    :class="{
                      'bg-green-100 text-green-800': req.status === 'success',
                      'bg-red-100 text-red-800': req.status === 'failed',
                      'bg-yellow-100 text-yellow-800': req.status === 'pending',
                      'bg-gray-100 text-gray-800': req.status === 'expired'
                    }"
                  >
                    {{ req.status }}
                  </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span class="px-2 py-1 text-xs font-semibold rounded-full"
                    :class="{
                      'bg-gray-100 text-gray-800': req.status2fa === 'disabled',
                      'bg-green-100 text-green-800': req.status2fa === 'passed',
                      'bg-red-100 text-red-800': req.status2fa === 'failed',
                      'bg-yellow-100 text-yellow-800': req.status2fa === 'processing'
                    }"
                  >
                    {{ req.status2fa }}
                  </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {{ req.ip_address || 'N/A' }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {{ formatDate(req.created_at) }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {{ formatDate(req.expires_at) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { userApi } from '../api/models'
import { UserWithProjects, Project, Permission, UserGroup, UserToken, AuthorizationRequest } from '../types'

const route = useRoute()
const router = useRouter()

const userId = route.params.id as string

// Data
const user = ref<UserWithProjects | null>(null)
const userProjects = ref<Project[]>([])
const userPermissions = ref<Permission[]>([])
const userGroups = ref<UserGroup[]>([])
const ownedProjects = ref<Project[]>([])
const userTokens = ref<UserToken[]>([])
const userAuthorizationRequests = ref<AuthorizationRequest[]>([])
const isLoading = ref(false)
const copiedTooltip = ref<string | null>(null)

// UI state
const activeTab = ref('projects')

const tabs = computed(() => {
  const baseTabs = [
    { id: 'projects', name: 'Projects' },
    { id: 'permissions', name: 'Permissions' },
    { id: 'groups', name: 'Groups' },
    { id: 'tokens', name: 'Tokens' },
    { id: 'authorization-requests', name: 'Authorization Requests' },
  ]
  
  // Add Ownership tab only if user has owned projects
  if (ownedProjects.value.length > 0) {
    baseTabs.push({ id: 'ownership', name: 'Ownership' })
  }
  
  return baseTabs
})

// Methods
const loadUser = async () => {
  isLoading.value = true
  try {
    const userData = await userApi.getWithDetails(userId)
    // Compute is_zero_user based on project_id
    user.value = {
      ...userData,
      is_zero_user: !userData.project_id
    }
    userProjects.value = userData.projects || []
    userPermissions.value = userData.permissions || []
    userGroups.value = userData.groups || []
    
    // Load owned projects
    try {
      ownedProjects.value = await userApi.getOwnedProjects(userId)
    } catch (error) {
      console.error('Failed to load owned projects:', error)
      ownedProjects.value = []
    }
    
    // Load tokens
    try {
      userTokens.value = await userApi.getTokens(userId)
    } catch (error) {
      console.error('Failed to load tokens:', error)
      userTokens.value = []
    }
    
    // Load authorization requests only if that tab is active
    if (activeTab.value === 'authorization-requests') {
      await loadAuthorizationRequests()
    }
  } catch (error) {
    console.error('Failed to load user:', error)
    console.error('Error details:', error)
  } finally {
    isLoading.value = false
  }
}

const viewProject = (projectId: string) => {
  router.push(`/projects/${projectId}`)
}

const editUser = () => {
  // Could open edit modal
  console.log('Edit user:', userId)
}

const formatDate = (dateString?: string) => {
  if (!dateString) return 'N/A'
  const date = new Date(dateString)
  return date.toLocaleDateString()
}

const copyToClipboard = async (text: string, tooltipId: string) => {
  try {
    await navigator.clipboard.writeText(text)
    copiedTooltip.value = tooltipId
    setTimeout(() => {
      copiedTooltip.value = null
    }, 2000)
  } catch (error) {
    console.error('Failed to copy to clipboard:', error)
    // Fallback for older browsers
    const textArea = document.createElement('textarea')
    textArea.value = text
    textArea.style.position = 'fixed'
    textArea.style.opacity = '0'
    document.body.appendChild(textArea)
    textArea.select()
    try {
      document.execCommand('copy')
      copiedTooltip.value = tooltipId
      setTimeout(() => {
        copiedTooltip.value = null
      }, 2000)
    } catch (err) {
      console.error('Fallback copy failed:', err)
    }
    document.body.removeChild(textArea)
  }
}

const loadAuthorizationRequests = async () => {
  try {
    isLoading.value = true
    const requests = await userApi.getAuthorizationRequests(userId, {
      limit: 1000,
      sort_by: 'created_at',
      order: 'desc'
    })
    userAuthorizationRequests.value = requests
  } catch (error) {
    console.error('Failed to load authorization requests:', error)
    userAuthorizationRequests.value = []
  } finally {
    isLoading.value = false
  }
}

watch(activeTab, (newTab) => {
  if (newTab === 'authorization-requests') {
    loadAuthorizationRequests()
  }
})

onMounted(() => {
  loadUser()
})
</script>
