<template>
  <div class="p-8">
    <div class="flex justify-between items-center mb-6">
      <div>
        <h1 class="text-3xl font-bold text-gray-900">Permissions</h1>
        <p class="mt-2 text-gray-600">Manage group permissions</p>
      </div>
    </div>

    <!-- Search and Filters -->
    <div class="card mb-6 grid grid-cols-1 md:grid-cols-3 gap-4">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Search by entity title..."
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
        v-model="selectedPermissionType"
        class="input w-full"
        @change="handleSearch"
      >
        <option value="">All Access Types</option>
        <option value="read">Read</option>
        <option value="write">Write</option>
        <option value="delete">Delete</option>
        <option value="admin">Admin</option>
      </select>
    </div>

    <!-- Permissions Table -->
    <div class="card">
      <div v-if="isLoading" class="flex justify-center py-8">
        <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      </div>

      <div v-else-if="permissions.length === 0" class="text-center py-8 text-gray-500">
        No permissions found
      </div>

      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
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
              <th 
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 select-none"
                @click="handleSort('entity')"
              >
                <div class="flex items-center gap-1">
                  Object
                  <span v-if="sortField === 'entity'" class="text-blue-600">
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
                Access Type
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Group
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
              v-for="perm in permissions"
              :key="perm.ID"
              class="hover:bg-gray-50"
            >
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                <router-link
                  v-if="perm.project_title && perm.project_id"
                  :to="`/projects/${perm.project_id}`"
                  class="text-blue-600 hover:text-blue-800 hover:underline"
                >
                  {{ perm.project_title }}
                </router-link>
                <span v-else class="text-gray-500">{{ perm.project_id || 'N/A' }}</span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                <router-link
                  v-if="perm.entity_title && perm.entity_id && perm.project_id"
                  :to="`/external-objects/${perm.project_id}/${perm.entity_id}`"
                  class="text-blue-600 hover:text-blue-800 hover:underline"
                >
                  {{ perm.entity_title }}
                </router-link>
                <span v-else class="text-gray-500">{{ perm.entity_id || 'N/A' }}</span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span class="px-2 py-1 text-xs font-semibold rounded-full"
                  :class="{
                    'bg-blue-100 text-blue-800': perm.permissions === 'read',
                    'bg-green-100 text-green-800': perm.permissions === 'write',
                    'bg-yellow-100 text-yellow-800': perm.permissions === 'delete',
                    'bg-red-100 text-red-800': perm.permissions === 'admin'
                  }"
                >
                  {{ perm.permissions }}
                </span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                <router-link
                  v-if="perm.group_name && perm.group_id && perm.project_id"
                  :to="`/groups/${perm.project_id}/${perm.group_id}`"
                  class="text-blue-600 hover:text-blue-800 hover:underline"
                >
                  {{ perm.group_name }}
                </router-link>
                <span v-else class="text-gray-500">{{ perm.group_id || 'N/A' }}</span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(perm.created_at) }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <button
                  @click="deletePermission(perm)"
                  class="text-red-600 hover:text-red-900"
                >
                  Delete
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Delete Confirmation Modal -->
    <div
      v-if="showDeleteModal"
      class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50"
      @click="showDeleteModal = false"
    >
      <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white" @click.stop>
        <div class="mt-3">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Delete Permission</h3>
          <p class="text-sm text-gray-600 mb-4">
            Are you sure you want to delete this permission? This action cannot be undone.
          </p>
          <div class="flex justify-end space-x-2">
            <button
              type="button"
              @click="showDeleteModal = false"
              class="btn-secondary"
            >
              Cancel
            </button>
            <button
              type="button"
              @click="confirmDelete"
              :disabled="isDeleting"
              class="btn bg-red-600 hover:bg-red-700 text-white disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <span v-if="isDeleting">Deleting...</span>
              <span v-else>Delete</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { permissionApi } from '../api/models/permission'
import { projectApi } from '../api/models/project'
import { useAuthStore } from '../stores/auth'
import { useDebounce } from '../composables/useDebounce'
import type { Permission } from '../types'
import type { Project } from '../types'

const authStore = useAuthStore()

const permissions = ref<Permission[]>([])
const projects = ref<Project[]>([])
const isLoading = ref(false)
const searchQuery = ref('')
const selectedProjectId = ref('')
const selectedPermissionType = ref('')

// Sorting
const sortField = ref<string | null>(null)
const sortOrder = ref<'asc' | 'desc'>('asc')

// Delete modal
const showDeleteModal = ref(false)
const isDeleting = ref(false)
const permissionToDelete = ref<Permission | null>(null)

const loadProjects = async () => {
  try {
    if (authStore.isMasterAdmin) {
      const allProjects = await projectApi.list({ limit: 1000 })
      projects.value = allProjects.items || []
    }
  } catch (error) {
    console.error('Failed to load projects:', error)
  }
}

const loadPermissions = async () => {
  isLoading.value = true
  try {
    if (authStore.isMasterAdmin) {
      const params: any = {
        permission_type: 'group',
        limit: 1000
      }
      
      if (selectedProjectId.value) {
        params.project_id = selectedProjectId.value
      }
      
      if (selectedPermissionType.value) {
        params.permissions = selectedPermissionType.value
      }
      
      if (searchQuery.value) {
        params.search = searchQuery.value
      }
      
      if (sortField.value) {
        params.sort_by = sortField.value
        params.order = sortOrder.value
      }
      
      const allPermissions = await permissionApi.getAll(params)
      permissions.value = allPermissions
    } else {
      // For non-master admins, we would need to load from their project
      // This is a simplified version - you may need to adjust based on your requirements
      permissions.value = []
    }
  } catch (error) {
    console.error('Failed to load permissions:', error)
  } finally {
    isLoading.value = false
  }
}

// Create debounced search function
const { debouncedFn: debouncedSearch } = useDebounce(() => {
  loadPermissions()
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
  loadPermissions()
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

const deletePermission = (perm: Permission) => {
  permissionToDelete.value = perm
  showDeleteModal.value = true
}

const confirmDelete = async () => {
  if (!permissionToDelete.value) return
  
  isDeleting.value = true
  try {
    // Note: You'll need to implement delete endpoint in the API
    // For now, this is a placeholder
    await permissionApi.deleteFromProject(
      permissionToDelete.value.project_id || '',
      permissionToDelete.value.ID
    )
    await loadPermissions()
    showDeleteModal.value = false
    permissionToDelete.value = null
  } catch (error) {
    console.error('Failed to delete permission:', error)
    alert('Failed to delete permission')
  } finally {
    isDeleting.value = false
  }
}

onMounted(async () => {
  await loadProjects()
  await loadPermissions()
})
</script>
