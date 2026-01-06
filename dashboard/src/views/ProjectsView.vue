<template>
  <div class="p-8">
    <div class="flex justify-between items-center mb-6">
      <div>
        <h1 class="text-3xl font-bold text-gray-900">Projects</h1>
        <p class="mt-2 text-gray-600">Manage AuthentityCore projects</p>
      </div>
      <button
        @click="showCreateModal = true"
        class="btn"
      >
        <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path>
        </svg>
        Create Project
      </button>
    </div>

    <!-- Search and Filters -->
    <div class="card mb-6">
      <div class="flex flex-col sm:flex-row gap-4">
        <div class="flex-1">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search projects..."
            class="input w-full"
            @input="handleSearch"
          />
        </div>
        <div class="flex-1">
          <select
            v-model="selectedOwnerId"
            class="input w-full"
            @change="handleSearch"
          >
            <option value="">All Owners</option>
            <option value="null">System (No Owner)</option>
            <option v-for="owner in projectOwners" :key="owner.ID" :value="owner.ID">
              {{ owner.name }}
            </option>
          </select>
        </div>
      </div>
    </div>

    <!-- Projects Table -->
    <div class="card">
      <div v-if="isLoading" class="flex justify-center py-8">
        <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      </div>

      <div v-else-if="projects.length === 0" class="text-center py-8 text-gray-500">
        No projects found
      </div>

      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th 
                class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100 select-none"
                @click="handleSort('title')"
              >
                <div class="flex items-center gap-1">
                  Title
                  <span v-if="sortField === 'title'" class="text-blue-600">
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
                @click="handleSort('owner')"
              >
                <div class="flex items-center gap-1">
                  Owner
                  <span v-if="sortField === 'owner'" class="text-blue-600">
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
                Users
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Groups
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Permissions
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                User Permissions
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
              v-for="project in projects"
              :key="project.ID"
              class="hover:bg-gray-50 cursor-pointer"
              @click="viewProject(project.ID)"
            >
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm font-medium text-gray-900">{{ project.title }}</div>
                <div class="text-sm text-gray-500">{{ project.ID }}</div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                <router-link
                  v-if="project.owner_id && project.owner_name"
                  :to="`/users/${project.owner_id}`"
                  class="text-blue-600 hover:text-blue-900 hover:underline"
                  @click.stop
                >
                  {{ project.owner_name }}
                </router-link>
                <span v-else class="text-gray-400 italic">System</span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span
                  :class="[
                    'px-2 inline-flex text-xs leading-5 font-semibold rounded-full',
                    project.active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  ]"
                >
                  {{ project.active ? 'Active' : 'Inactive' }}
                </span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ project.users_count || 0 }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ project.groups_count || 0 }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ project.permissions_count || 0 }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ project.user_permissions_count || 0 }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(project.created_at) }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <div class="flex space-x-2">
                  <button
                    @click.stop="viewProject(project.ID)"
                    class="text-blue-600 hover:text-blue-900"
                  >
                    View
                  </button>
                  <button
                    @click.stop="rotateSecret(project)"
                    class="text-orange-600 hover:text-orange-900"
                  >
                    Rotate Key
                  </button>
                  <button
                    v-if="authStore.isMasterAdmin"
                    @click.stop="deleteProject(project)"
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

      <!-- Pagination -->
      <div v-if="totalPages > 1" class="flex items-center justify-between px-6 py-3 bg-gray-50 border-t">
        <div class="text-sm text-gray-700">
          Showing {{ (currentPage - 1) * pageSize + 1 }} to {{ Math.min(currentPage * pageSize, totalItems) }} of {{ totalItems }} results
        </div>
        <div class="flex space-x-2">
          <button
            @click="goToPage(currentPage - 1)"
            :disabled="currentPage === 1"
            class="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Previous
          </button>
          <button
            v-for="page in visiblePages"
            :key="page"
            @click="goToPage(page)"
            :class="page === currentPage ? 'btn' : 'btn-secondary'"
          >
            {{ page }}
          </button>
          <button
            @click="goToPage(currentPage + 1)"
            :disabled="currentPage === totalPages"
            class="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Next
          </button>
        </div>
      </div>
    </div>

    <!-- Create Project Modal -->
    <div
      v-if="showCreateModal"
      class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50"
      @click="showCreateModal = false"
    >
      <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white" @click.stop>
        <div class="mt-3">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Create New Project</h3>
          <form @submit.prevent="createProject">
            <div class="mb-4">
              <label for="projectTitle" class="block text-sm font-medium text-gray-700 mb-2">
                Project Title
              </label>
              <input
                id="projectTitle"
                v-model="newProject.title"
                type="text"
                required
                class="input w-full"
                placeholder="Enter project title"
              />
            </div>
            <div class="mb-4">
              <label for="projectDescription" class="block text-sm font-medium text-gray-700 mb-2">
                Description (Optional)
              </label>
              <textarea
                id="projectDescription"
                v-model="newProject.description"
                rows="3"
                class="input w-full"
                placeholder="Enter project description"
              ></textarea>
            </div>
            <div class="flex justify-end space-x-2">
              <button
                type="button"
                @click="showCreateModal = false"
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
                <span v-else>Create</span>
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { projectApi, authApi } from '../api/models'
import { Project } from '../types'
import { useAuthStore } from '../stores/auth'
import { useDebounce } from '../composables/useDebounce'

const router = useRouter()
const authStore = useAuthStore()

// Data
const projects = ref<Project[]>([])
const isLoading = ref(false)
const totalItems = ref(0)
const totalPages = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

// Filters
const searchQuery = ref('')
const selectedOwnerId = ref('')
const projectOwners = ref<Array<{ ID: string; name: string }>>([])

// Sorting
const sortField = ref<string | null>(null)
const sortOrder = ref<'asc' | 'desc'>('asc')

// Modal
const showCreateModal = ref(false)
const newProject = reactive({
  title: '',
  description: '',
})
const isCreating = ref(false)

// Computed
const visiblePages = computed(() => {
  const pages: number[] = []
  const start = Math.max(1, currentPage.value - 2)
  const end = Math.min(totalPages.value, currentPage.value + 2)

  for (let i = start; i <= end; i++) {
    pages.push(i)
  }

  return pages
})

// Methods
const loadProjects = async () => {
  isLoading.value = true
  try {
    // Use paginated API for both master admin and regular users
    const params: any = {
      page: currentPage.value,
      limit: pageSize.value,
      search: searchQuery.value || undefined,
    }
    
    if (sortField.value) {
      params.sort_by = sortField.value
      params.order = sortOrder.value
    } else {
      // Default sorting
      params.sort_by = 'created_at'
      params.order = 'desc'
    }
    
    if (selectedOwnerId.value) {
      params.owner_id = selectedOwnerId.value
    }
    
    const response = await projectApi.list(params)

    projects.value = response.items
    totalItems.value = response.total
    totalPages.value = response.totalPages
  } catch (error) {
    console.error('Failed to load projects:', error)
  } finally {
    isLoading.value = false
  }
}

const loadProjectOwners = async () => {
  try {
    // Get all projects to extract unique owners
    const allProjects = await authApi.getAllProjects()
    const ownerIds = new Set<string>()
    
    allProjects.forEach((project: any) => {
      if (project.owner_id) {
        ownerIds.add(project.owner_id)
      }
    })
    
    if (ownerIds.size > 0) {
      // Get owner users
      const allUsers = await authApi.getAllUsers()
      const owners = allUsers.filter((user: any) => ownerIds.has(user.ID))
      projectOwners.value = owners.map((user: any) => ({
        ID: user.ID,
        name: user.name
      }))
    }
  } catch (error) {
    console.error('Failed to load project owners:', error)
  }
}

// Create debounced search function
const { debouncedFn: debouncedSearch } = useDebounce(() => {
  currentPage.value = 1
  loadProjects()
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
  currentPage.value = 1
  loadProjects()
}

const goToPage = (page: number) => {
  currentPage.value = page
  loadProjects()
}

const viewProject = (id: string) => {
  router.push(`/projects/${id}`)
}

const createProject = async () => {
  isCreating.value = true
  try {
    await projectApi.createProject(newProject)
    showCreateModal.value = false
    newProject.title = ''
    newProject.description = ''
    loadProjects()
  } catch (error) {
    console.error('Failed to create project:', error)
  } finally {
    isCreating.value = false
  }
}

const rotateSecret = async (project: Project) => {
  if (confirm(`Are you sure you want to rotate the secret for "${project.title}"? This will invalidate the current project key.`)) {
    try {
      await projectApi.rotateSecret(project.ID)
      alert('Project secret rotated successfully')
    } catch (error) {
      console.error('Failed to rotate secret:', error)
      alert('Failed to rotate project secret')
    }
  }
}

const deleteProject = async (project: Project) => {
  if (confirm(`Are you sure you want to delete "${project.title}"? This action cannot be undone.`)) {
    try {
      if (authStore.isMasterAdmin) {
        await authApi.deleteProject(project.ID)
      } else {
        await projectApi.delete(project.ID)
      }
      loadProjects()
    } catch (error) {
      console.error('Failed to delete project:', error)
      alert('Failed to delete project')
    }
  }
}

const formatDate = (dateString?: string) => {
  if (!dateString) return 'N/A'
  const date = new Date(dateString)
  return date.toLocaleDateString()
}

// Watchers
watch([searchQuery, selectedOwnerId], () => {
  currentPage.value = 1
  loadProjects()
})

// Lifecycle
onMounted(async () => {
  if (authStore.isMasterAdmin) {
    await loadProjectOwners()
  }
  loadProjects()
})
</script>
