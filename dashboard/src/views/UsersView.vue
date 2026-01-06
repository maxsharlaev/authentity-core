<template>
  <div class="p-8">
    <div class="flex justify-between items-center mb-6">
      <div>
        <h1 class="text-3xl font-bold text-gray-900">Users</h1>
        <p class="mt-2 text-gray-600">Manage system users</p>
      </div>
      <div class="flex space-x-2">
        <button
          @click="showCreateModal = true"
          class="btn"
        >
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path>
          </svg>
          Create Project User
        </button>

        <button
          v-if="authStore.isMasterAdmin"
          @click="showCreateZeroUserModal = true"
          class="btn btn-secondary"
        >
          <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path>
          </svg>
          Create Zero User
        </button>
      </div>
    </div>

    <!-- Search and Filters -->
    <div class="card mb-6">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search users..."
            class="input w-full"
            @input="handleSearch"
          />
        </div>
        <div>
          <select
            v-model="selectedProjectId"
            class="input w-full"
            @change="handleFilterChange"
          >
            <option value="">All Projects</option>
            <option value="null">Zero Users (No Project)</option>
            <option
              v-for="project in projects"
              :key="project.ID"
              :value="project.ID"
            >
              {{ project.title }}
            </option>
          </select>
        </div>
        <div>
          <select
            v-model="selectedActiveStatus"
            class="input w-full"
            @change="handleFilterChange"
          >
            <option value="">All Status</option>
            <option value="true">Active</option>
            <option value="false">Inactive</option>
          </select>
        </div>
      </div>
    </div>

    <!-- Users Table -->
    <div class="card">
      <div v-if="isLoading" class="flex justify-center py-8">
        <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      </div>

      <div v-else-if="users.length === 0" class="text-center py-8 text-gray-500">
        No users found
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
                  Name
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
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Type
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
              v-for="user in users"
              :key="user.ID"
              class="hover:bg-gray-50 cursor-pointer"
              @click="viewUser(user.ID)"
            >
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm font-medium text-gray-900">{{ user.name }}</div>
                <div class="text-sm text-gray-500">{{ user.ID }}</div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="[
                    'px-2 inline-flex text-xs leading-5 font-semibold rounded-full',
                    user.is_zero_user
                      ? 'bg-red-100 text-red-800'
                      : 'bg-green-100 text-green-800'
                  ]"
                >
                  {{ user.is_zero_user ? 'Zero User' : 'Project User' }}
                </span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ user.project_title || (user.project_id ? user.project_id : 'N/A') }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="[
                    'px-2 inline-flex text-xs leading-5 font-semibold rounded-full',
                    user.active
                      ? 'bg-green-100 text-green-800'
                      : 'bg-red-100 text-red-800'
                  ]"
                >
                  {{ user.active ? 'Active' : 'Inactive' }}
                </span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(user.created_at) }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <div class="flex space-x-2">
                  <button
                    @click.stop="viewUser(user.ID)"
                    class="text-blue-600 hover:text-blue-900"
                  >
                    View
                  </button>
                  <button
                    @click.stop="deleteUser(user)"
                    class="text-red-600 hover:text-red-900"
                  >
                    Delete
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Create Zero User Modal -->
      <div
        v-if="showCreateZeroUserModal"
        class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50"
        @click="showCreateZeroUserModal = false"
      >
        <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white" @click.stop>
          <div class="mt-3">
            <h3 class="text-lg font-medium text-gray-900 mb-4">Create Zero User (System Administrator)</h3>
            <form @submit.prevent="createZeroUser">
              <div class="mb-4">
                <label for="zeroUserName" class="block text-sm font-medium text-gray-700 mb-2">
                  Username
                </label>
                <input
                  id="zeroUserName"
                  v-model="zeroUserForm.name"
                  type="text"
                  required
                  class="input w-full"
                  placeholder="Enter username"
                />
              </div>
              <div class="mb-4">
                <label for="zeroUserPassword" class="block text-sm font-medium text-gray-700 mb-2">
                  Password
                </label>
                <input
                  id="zeroUserPassword"
                  v-model="zeroUserForm.password"
                  type="password"
                  required
                  class="input w-full"
                  placeholder="Enter password"
                />
              </div>
              <div class="flex justify-end space-x-2">
                <button
                  type="button"
                  @click="showCreateZeroUserModal = false"
                  class="btn-secondary"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  :disabled="isCreating"
                  class="btn disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <span v-if="isCreating">Creating...</span>
                  <span v-else>Create Zero User</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { userApi, authApi } from '../api/models'
import { User, Project } from '../types'
import { useAuthStore } from '../stores/auth'
import { useDebounce } from '../composables/useDebounce'

const router = useRouter()
const authStore = useAuthStore()

// Data
const users = ref<User[]>([])
const projects = ref<Project[]>([])
const isLoading = ref(false)
const searchQuery = ref('')
const selectedProjectId = ref<string>('')
const selectedActiveStatus = ref<string>('')
const showCreateModal = ref(false)
const showCreateZeroUserModal = ref(false)

// Sorting
const sortField = ref<string | null>(null)
const sortOrder = ref<'asc' | 'desc'>('asc')

// Zero user form
const zeroUserForm = reactive({
  name: '',
  password: '',
})
const isCreating = ref(false)

// Methods
const loadProjects = async () => {
  if (authStore.isMasterAdmin) {
    try {
      projects.value = await authApi.getAllProjects()
    } catch (error) {
      console.error('Failed to load projects:', error)
    }
  }
}

const loadUsers = async () => {
  isLoading.value = true
  try {
    if (authStore.isMasterAdmin) {
      // Master admin: load ALL users from internal API with filters
      const params: { project_id?: string; active?: boolean; search?: string; sort_by?: string; order?: 'asc' | 'desc' } = {}
      
      if (searchQuery.value) {
        params.search = searchQuery.value
      }
      
      if (selectedProjectId.value) {
        if (selectedProjectId.value === 'null') {
          params.project_id = 'null' // Special case for zero users
        } else {
          params.project_id = selectedProjectId.value
        }
      }
      
      if (selectedActiveStatus.value !== '') {
        params.active = selectedActiveStatus.value === 'true'
      }
      
      if (sortField.value) {
        params.sort_by = sortField.value
        params.order = sortOrder.value
      }
      
      const allUsers = await authApi.getAllUsers(params)
      // Compute is_zero_user for each user
      users.value = allUsers.map(user => ({
        ...user,
        is_zero_user: !user.project_id
      }))
    } else {
      // Regular user: load accessible users
      const response = await userApi.listAll()
      // Compute is_zero_user for each user and apply client-side filters
      let filteredUsers = response.map(user => ({
        ...user,
        is_zero_user: !user.project_id
      }))
      
      // Apply client-side search filter
      if (searchQuery.value) {
        filteredUsers = filteredUsers.filter(user =>
          user.name.toLowerCase().includes(searchQuery.value.toLowerCase())
        )
      }
      
      // Apply client-side project filter
      if (selectedProjectId.value) {
        if (selectedProjectId.value === 'null') {
          filteredUsers = filteredUsers.filter(user => !user.project_id)
        } else {
          filteredUsers = filteredUsers.filter(user => user.project_id === selectedProjectId.value)
        }
      }
      
      // Apply client-side active filter
      if (selectedActiveStatus.value !== '') {
        const isActive = selectedActiveStatus.value === 'true'
        filteredUsers = filteredUsers.filter(user => user.active === isActive)
      }
      
      // Apply client-side sorting
      if (sortField.value) {
        filteredUsers.sort((a, b) => {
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
      
      users.value = filteredUsers
    }
  } catch (error) {
    console.error('Failed to load users:', error)
  } finally {
    isLoading.value = false
  }
}

// Create debounced search function
const { debouncedFn: debouncedSearch } = useDebounce(() => {
  loadUsers()
}, 1000)

const handleSearch = () => {
  debouncedSearch()
}

const handleFilterChange = () => {
  loadUsers() // Filters don't need debounce, they trigger immediately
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
  loadUsers()
}

const viewUser = (id: string) => {
  router.push(`/users/${id}`)
}

const deleteUser = async (user: User) => {
  if (confirm(`Are you sure you want to delete "${user.name}"? This action cannot be undone.`)) {
    try {
      await userApi.delete(user.ID)
      loadUsers()
    } catch (error) {
      console.error('Failed to delete user:', error)
      alert('Failed to delete user')
    }
  }
}

const createZeroUser = async () => {
  isCreating.value = true
  try {
    await authApi.createZeroUser(zeroUserForm)
    showCreateZeroUserModal.value = false
    zeroUserForm.name = ''
    zeroUserForm.password = ''
    loadUsers()
  } catch (error) {
    console.error('Failed to create zero user:', error)
    alert('Failed to create zero user')
  } finally {
    isCreating.value = false
  }
}

const formatDate = (dateString?: string) => {
  if (!dateString) return 'N/A'
  const date = new Date(dateString)
  return date.toLocaleDateString()
}

onMounted(() => {
  loadProjects()
  loadUsers()
})
</script>
