<template>
  <div class="p-8">
    <div class="flex justify-between items-center mb-6">
      <div>
        <h1 class="text-3xl font-bold text-gray-900">Groups</h1>
        <p class="mt-2 text-gray-600">Manage user groups</p>
      </div>
    </div>

    <!-- Search and Filters -->
    <div class="card mb-6 grid grid-cols-1 md:grid-cols-3 gap-4">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Search groups..."
        class="input w-full"
        @input="handleSearch"
      />
      <select
        v-model="selectedProjectId"
        class="input w-full"
        @change="handleSearch"
      >
        <option value="">All Projects</option>
        <option v-for="project in projects" :key="project.ID" :value="project.ID">
          {{ project.title }}
        </option>
      </select>
      <select
        v-model="selectedActiveStatus"
        class="input w-full"
        @change="handleSearch"
      >
        <option value="">All Status</option>
        <option value="true">Active</option>
        <option value="false">Inactive</option>
      </select>
    </div>

    <!-- Groups Table -->
    <div class="card">
      <div v-if="isLoading" class="flex justify-center py-8">
        <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      </div>

      <div v-else-if="groups.length === 0" class="text-center py-8 text-gray-500">
        No groups found
      </div>

      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th 
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 select-none"
                @click="handleSort('name')"
              >
                <div class="flex items-center gap-1">
                  Title
                  <span v-if="sortField === 'name'" class="text-blue-600">
                    <svg v-if="sortOrder === 'asc'" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 15l7-7 7 7"></path>
                    </svg>
                    <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                    </svg>
                  </span>
                </div>
              </th>
              <th 
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 select-none"
                @click="handleSort('project')"
              >
                <div class="flex items-center gap-1">
                  Project
                  <span v-if="sortField === 'project'" class="text-blue-600">
                    <svg v-if="sortOrder === 'asc'" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 15l7-7 7 7"></path>
                    </svg>
                    <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                    </svg>
                  </span>
                </div>
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Members
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Permissions
              </th>
              <th 
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 select-none"
                @click="handleSort('created_at')"
              >
                <div class="flex items-center gap-1">
                  Created
                  <span v-if="sortField === 'created_at'" class="text-blue-600">
                    <svg v-if="sortOrder === 'asc'" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 15l7-7 7 7"></path>
                    </svg>
                    <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
                    </svg>
                  </span>
                </div>
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr
              v-for="group in groups"
              :key="group.ID"
              class="hover:bg-gray-50 cursor-pointer"
              @click="viewGroup(group.project_id, group.ID)"
            >
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm font-medium text-gray-900">{{ group.name }}</div>
                <div class="text-sm text-gray-500">{{ group.ID }}</div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                <router-link
                  v-if="group.project_title"
                  :to="`/projects/${group.project_id}`"
                  class="text-blue-600 hover:text-blue-800 hover:underline"
                  @click.stop
                >
                  {{ group.project_title }}
                </router-link>
                <span v-else class="text-gray-500">{{ group.project_id }}</span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="[
                    'px-2 inline-flex text-xs leading-5 font-semibold rounded-full',
                    group.active !== false
                      ? 'bg-green-100 text-green-800'
                      : 'bg-red-100 text-red-800'
                  ]"
                >
                  {{ group.active !== false ? 'Active' : 'Inactive' }}
                </span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ group.users_count || 0 }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ group.permissions_count || 0 }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(group.created_at) }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <div class="flex space-x-2">
                  <button
                    @click.stop="viewGroup(group.project_id, group.ID)"
                    class="text-blue-600 hover:text-blue-900"
                  >
                    View
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { groupApi } from '../api/models/group'
import { projectApi } from '../api/models/project'
import { useAuthStore } from '../stores/auth'
import { useDebounce } from '../composables/useDebounce'
import type { UserGroup } from '../types'
import type { Project } from '../types'

const router = useRouter()
const authStore = useAuthStore()

const groups = ref<UserGroup[]>([])
const projects = ref<Project[]>([])
const isLoading = ref(false)
const searchQuery = ref('')
const selectedProjectId = ref('')
const selectedActiveStatus = ref('')

// Sorting
const sortField = ref<string | null>(null)
const sortOrder = ref<'asc' | 'desc'>('asc')

const loadProjects = async () => {
  try {
    if (authStore.isMasterAdmin) {
      const allProjects = await projectApi.list({ limit: 1000 })
      projects.value = allProjects.items || []
    } else {
      const userProjects = await projectApi.list({ limit: 1000 })
      projects.value = userProjects.items || []
    }
  } catch (error) {
    console.error('Failed to load projects:', error)
  }
}

const loadGroups = async () => {
  isLoading.value = true
  try {
    const params: any = {
      limit: 1000,
    }
    
    if (searchQuery.value) {
      params.search = searchQuery.value
    }
    
    if (selectedProjectId.value) {
      params.project_id = selectedProjectId.value
    }
    
    if (selectedActiveStatus.value !== '') {
      params.active = selectedActiveStatus.value === 'true'
    }
    
    if (sortField.value) {
      params.sort_by = sortField.value
      params.order = sortOrder.value
    }

    if (authStore.isMasterAdmin) {
      groups.value = await groupApi.getAll(params)
    } else {
      // For regular users, load groups from their accessible projects
      const accessibleGroups: UserGroup[] = []
      const projectParams: any = {}
      
      if (selectedActiveStatus.value !== '') {
        projectParams.active = selectedActiveStatus.value === 'true'
      }
      
      if (sortField.value) {
        projectParams.sort_by = sortField.value
        projectParams.order = sortOrder.value
      }
      
      for (const project of projects.value) {
        try {
          const projectGroups = await groupApi.getForProject(project.ID, projectParams)
          accessibleGroups.push(...projectGroups)
        } catch (error) {
          console.error(`Failed to load groups for project ${project.ID}:`, error)
        }
      }
      
      // Apply filters
      let filtered = accessibleGroups
      if (searchQuery.value) {
        filtered = filtered.filter(group => 
          group.name.toLowerCase().includes(searchQuery.value.toLowerCase())
        )
      }
      if (selectedProjectId.value) {
        filtered = filtered.filter(group => group.project_id === selectedProjectId.value)
      }
      
      // Apply client-side sorting if not already sorted by server
      if (sortField.value) {
        filtered.sort((a, b) => {
          let aVal: any
          let bVal: any
          
          if (sortField.value === 'name') {
            aVal = a.name || ''
            bVal = b.name || ''
          } else if (sortField.value === 'project') {
            // Sort by project title, fallback to project_id if title is not available
            aVal = (a.project_title || a.project_id || '').toLowerCase()
            bVal = (b.project_title || b.project_id || '').toLowerCase()
          } else if (sortField.value === 'created_at') {
            aVal = a.created_at ? new Date(a.created_at).getTime() : 0
            bVal = b.created_at ? new Date(b.created_at).getTime() : 0
          } else {
            return 0
          }
          
          if (aVal < bVal) return sortOrder.value === 'asc' ? -1 : 1
          if (aVal > bVal) return sortOrder.value === 'asc' ? 1 : -1
          return 0
        })
      }
      
      groups.value = filtered
    }
  } catch (error) {
    console.error('Failed to load groups:', error)
  } finally {
    isLoading.value = false
  }
}

// Create debounced search function
const { debouncedFn: debouncedSearch } = useDebounce(() => {
  loadGroups()
}, 1000)

const handleSearch = () => {
  debouncedSearch()
}

const handleSort = (field: string) => {
  if (sortField.value === field) {
    // Toggle order: asc -> desc -> none
    if (sortOrder.value === 'asc') {
      sortOrder.value = 'desc'
    } else {
      // Reset to no sorting
      sortField.value = null
      sortOrder.value = 'asc'
    }
  } else {
    // New field, start with asc
    sortField.value = field
    sortOrder.value = 'asc'
  }
  loadGroups()
}

const viewGroup = (projectId: string, groupId: string) => {
  router.push(`/groups/${projectId}/${groupId}`)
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

onMounted(async () => {
  await loadProjects()
  await loadGroups()
})
</script>
