<template>
  <div class="p-8">
    <div class="flex justify-between items-center mb-6">
      <div>
        <h1 class="text-3xl font-bold text-gray-900">External Objects</h1>
        <p class="mt-2 text-gray-600">Manage external objects</p>
      </div>
    </div>

    <!-- Search and Filters -->
    <div class="card mb-6 grid grid-cols-1 md:grid-cols-2 gap-4">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Search external objects..."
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
    </div>

    <!-- External Objects Table -->
    <div class="card">
      <div v-if="isLoading" class="flex justify-center py-8">
        <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      </div>

      <div v-else-if="externalObjects.length === 0" class="text-center py-8 text-gray-500">
        No external objects found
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
              v-for="obj in externalObjects"
              :key="obj.ID"
              class="hover:bg-gray-50 cursor-pointer"
              @click="viewObject(obj.project_id, obj.ID)"
            >
              <td class="px-6 py-4 whitespace-nowrap">
                <div class="text-sm font-medium text-gray-900">{{ obj.title }}</div>
                <div class="text-sm text-gray-500">{{ obj.ID }}</div>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                <router-link
                  v-if="obj.project_title"
                  :to="`/projects/${obj.project_id}`"
                  class="text-blue-600 hover:text-blue-800 hover:underline"
                  @click.stop
                >
                  {{ obj.project_title }}
                </router-link>
                <span v-else class="text-gray-500">{{ obj.project_id }}</span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ obj.permissions_count || 0 }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ obj.user_permissions_count || 0 }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                {{ formatDate(obj.created_at) }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                <div class="flex space-x-2">
                  <button
                    @click.stop="viewObject(obj.project_id, obj.ID)"
                    class="text-blue-600 hover:text-blue-900"
                  >
                    View
                  </button>
                  <button
                    @click.stop="editObject(obj)"
                    class="text-green-600 hover:text-green-900"
                  >
                    Edit
                  </button>
                  <button
                    @click.stop="deleteObject(obj)"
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
    </div>

    <!-- Edit Modal -->
    <div
      v-if="showEditModal"
      class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50"
      @click="showEditModal = false"
    >
      <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white" @click.stop>
        <div class="mt-3">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Edit External Object</h3>
          <form @submit.prevent="saveEdit">
            <div class="mb-4">
              <label for="editTitle" class="block text-sm font-medium text-gray-700 mb-2">
                Title
              </label>
              <input
                id="editTitle"
                v-model="editForm.title"
                type="text"
                required
                class="input w-full"
                placeholder="Enter object title"
              />
            </div>
            <div class="mb-4">
              <label for="editData" class="block text-sm font-medium text-gray-700 mb-2">
                Data (JSON)
              </label>
              <textarea
                id="editData"
                v-model="editForm.dataJson"
                rows="4"
                class="input w-full font-mono text-sm"
                placeholder='{"key": "value"}'
              ></textarea>
            </div>
            <div class="flex justify-end space-x-2">
              <button
                type="button"
                @click="showEditModal = false"
                class="btn-secondary"
              >
                Cancel
              </button>
              <button
                type="submit"
                :disabled="isSaving"
                class="btn disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <span v-if="isSaving">Saving...</span>
                <span v-else>Save</span>
              </button>
            </div>
          </form>
        </div>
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
          <h3 class="text-lg font-medium text-gray-900 mb-4">Delete External Object</h3>
          <p class="text-sm text-gray-600 mb-4">
            Are you sure you want to delete "{{ objectToDelete?.title }}"? This action cannot be undone.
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
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { externalObjectApi } from '../api/models/external-object'
import { projectApi } from '../api/models/project'
import { useAuthStore } from '../stores/auth'
import { useDebounce } from '../composables/useDebounce'
import type { ExternalObject } from '../types'
import type { Project } from '../types'

const router = useRouter()
const authStore = useAuthStore()

const externalObjects = ref<ExternalObject[]>([])
const projects = ref<Project[]>([])
const isLoading = ref(false)
const searchQuery = ref('')
const selectedProjectId = ref('')

// Sorting
const sortField = ref<string | null>(null)
const sortOrder = ref<'asc' | 'desc'>('asc')

// Edit/Delete modals
const showEditModal = ref(false)
const showDeleteModal = ref(false)
const isSaving = ref(false)
const isDeleting = ref(false)
const objectToDelete = ref<ExternalObject | null>(null)
const editForm = ref({
  projectId: '',
  objectId: '',
  title: '',
  dataJson: ''
})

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

const loadExternalObjects = async () => {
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
    
    if (sortField.value) {
      params.sort_by = sortField.value
      params.order = sortOrder.value
    }

    if (authStore.isMasterAdmin) {
      externalObjects.value = await externalObjectApi.getAll(params)
    } else {
      // For regular users, load objects from their accessible projects
      const accessibleObjects: ExternalObject[] = []
      for (const project of projects.value) {
        try {
          const projectObjects = await externalObjectApi.getForProject(project.ID)
          accessibleObjects.push(...projectObjects)
        } catch (error) {
          console.error(`Failed to load objects for project ${project.ID}:`, error)
        }
      }
      
      // Apply filters
      let filtered = accessibleObjects
      if (searchQuery.value) {
        filtered = filtered.filter(obj => 
          obj.title.toLowerCase().includes(searchQuery.value.toLowerCase())
        )
      }
      if (selectedProjectId.value) {
        filtered = filtered.filter(obj => obj.project_id === selectedProjectId.value)
      }
      
      // Apply client-side sorting
      if (sortField.value) {
        filtered.sort((a, b) => {
          let aVal: any
          let bVal: any
          
          if (sortField.value === 'title') {
            aVal = a.title || ''
            bVal = b.title || ''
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
      
      externalObjects.value = filtered
    }
  } catch (error) {
    console.error('Failed to load external objects:', error)
  } finally {
    isLoading.value = false
  }
}

// Create debounced search function
const { debouncedFn: debouncedSearch } = useDebounce(() => {
  loadExternalObjects()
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
  loadExternalObjects()
}

const viewObject = (projectId: string, objectId: string) => {
  router.push(`/external-objects/${projectId}/${objectId}`)
}

const editObject = (obj: ExternalObject) => {
  editForm.value = {
    projectId: obj.project_id,
    objectId: obj.ID,
    title: obj.title,
    dataJson: obj.data ? JSON.stringify(obj.data, null, 2) : ''
  }
  showEditModal.value = true
}

const saveEdit = async () => {
  isSaving.value = true
  try {
    let data = null
    if (editForm.value.dataJson.trim()) {
      try {
        data = JSON.parse(editForm.value.dataJson)
      } catch (error) {
        alert('Invalid JSON format in Data field')
        isSaving.value = false
        return
      }
    }
    
    await externalObjectApi.updateInProject(
      editForm.value.projectId,
      editForm.value.objectId,
      {
        title: editForm.value.title,
        data: data
      }
    )
    
    showEditModal.value = false
    await loadExternalObjects()
  } catch (error) {
    console.error('Failed to update external object:', error)
    alert('Failed to update external object')
  } finally {
    isSaving.value = false
  }
}

const deleteObject = (obj: ExternalObject) => {
  objectToDelete.value = obj
  showDeleteModal.value = true
}

const confirmDelete = async () => {
  if (!objectToDelete.value) return
  
  isDeleting.value = true
  try {
    await externalObjectApi.deleteFromProject(
      objectToDelete.value.project_id,
      objectToDelete.value.ID
    )
    
    showDeleteModal.value = false
    objectToDelete.value = null
    await loadExternalObjects()
  } catch (error) {
    console.error('Failed to delete external object:', error)
    alert('Failed to delete external object')
  } finally {
    isDeleting.value = false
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

onMounted(async () => {
  await loadProjects()
  await loadExternalObjects()
})
</script>
