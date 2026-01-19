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
        Back to Projects
      </button>
      {{ activeTab }}
      <div class="flex justify-between items-start gap-4">
        <div class="flex-1 min-w-0">
          <h1 class="text-3xl font-bold text-gray-900">{{ project?.title }}</h1>
          <div class="mt-6 grid grid-cols-1 md:grid-cols-3 gap-3">
            <!-- Project ID -->
            <div class="border-2 border-blue-300 bg-blue-50 rounded-lg p-3 shadow-sm">
              <div class="flex items-center justify-between">
                <div class="flex-1">
                  <div class="flex items-center gap-2 mb-1">
                    <svg class="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"></path>
                    </svg>
                    <p class="text-sm font-semibold text-blue-900">Project ID</p>
                  </div>
                  <p class="font-mono text-sm text-gray-800 break-all">{{ project?.ID }}</p>
                </div>
                <button
                  @click="copyToClipboard(project?.ID || '', 'projectId')"
                  class="relative ml-3 inline-flex items-center justify-center p-2 text-blue-600 hover:text-blue-700 hover:bg-blue-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-colors"
                  :title="copiedTooltip === 'projectId' ? 'Copied!' : 'Copy ID'"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
                  </svg>
                  <span
                    v-if="copiedTooltip === 'projectId'"
                    class="absolute -top-10 left-1/2 transform -translate-x-1/2 px-2 py-1 text-xs font-medium text-white bg-gray-800 rounded shadow-lg whitespace-nowrap z-10"
                  >
                    Copied!
                  </span>
                </button>
              </div>
            </div>

            <!-- Project Secret -->
            <div class="border-2 border-amber-300 bg-amber-50 rounded-lg p-3 shadow-sm">
              <div class="flex items-center justify-between">
                <div class="flex-1">
                  <div class="flex items-center gap-2 mb-1">
                    <svg class="w-4 h-4 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"></path>
                    </svg>
                    <p class="text-sm font-semibold text-amber-900">Project Secret</p>
                  </div>
                  <p class="font-mono text-sm text-gray-800 break-all">{{ project?.secret }}</p>
                </div>
                <button
                  @click="copyToClipboard(project?.secret || '', 'projectSecret')"
                  class="relative ml-3 inline-flex items-center justify-center p-2 text-amber-600 hover:text-amber-700 hover:bg-amber-100 rounded-md focus:outline-none focus:ring-2 focus:ring-amber-500 focus:ring-offset-2 transition-colors"
                  :title="copiedTooltip === 'projectSecret' ? 'Copied!' : 'Copy Secret'"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
                  </svg>
                  <span
                    v-if="copiedTooltip === 'projectSecret'"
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
              <p class="text-sm text-gray-800">{{ formatDate(project?.created_at) }}</p>
            </div>
          </div>
        </div>
        <div class="flex space-x-2 flex-shrink-0">
          <button
            @click="rotateSecret"
            class="btn-secondary whitespace-nowrap"
          >
            Rotate Secret
          </button>
          <button
            @click="editProject"
            class="btn whitespace-nowrap"
          >
            Edit Project
          </button>
        </div>
      </div>
    </div>

    <!-- Project Stats -->
    <div class="grid grid-cols-1 md:grid-cols-5 gap-6 mb-8">
      <div class="card">
        <div class="flex items-center">
          <div class="p-2 bg-green-100 rounded-lg">
            <UsersIcon class="w-6 h-6 text-green-600" />
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Users</p>
            <p class="text-2xl font-semibold text-gray-900">{{ project?.users_count || 0 }}</p>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center">
          <div class="p-2 bg-purple-100 rounded-lg">
            <svg class="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"></path>
            </svg>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Groups</p>
            <p class="text-2xl font-semibold text-gray-900">{{ project?.groups_count || 0 }}</p>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center">
          <div class="p-2 bg-orange-100 rounded-lg">
            <svg class="w-6 h-6 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path>
            </svg>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">Permissions</p>
            <p class="text-2xl font-semibold text-gray-900">{{ project?.permissions_count || 0 }}</p>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center">
          <div class="p-2 bg-indigo-100 rounded-lg">
            <svg class="w-6 h-6 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
            </svg>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">User Permissions</p>
            <p class="text-2xl font-semibold text-gray-900">{{ project?.user_permissions_count || 0 }}</p>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="flex items-center">
          <div class="p-2 bg-blue-100 rounded-lg">
            <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
            </svg>
          </div>
          <div class="ml-4">
            <p class="text-sm font-medium text-gray-600">External Objects</p>
            <p class="text-2xl font-semibold text-gray-900">{{ externalObjects.length }}</p>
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
        <div class="flex justify-between items-center mb-4">
          <h3 class="text-lg font-medium text-gray-900">Project Users</h3>
          <button
            @click="showCreateUserModal = true"
            class="btn"
          >
            Add User
          </button>
        </div>

        <div v-if="users.length === 0" class="text-center py-8 text-gray-500">
          No users in this project
        </div>

        <div v-else class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Name</th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Type</th>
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
                      user.is_zero_user
                        ? 'bg-red-100 text-red-800'
                        : 'bg-green-100 text-green-800'
                    ]"
                  >
                    {{ user.is_zero_user ? 'Zero User' : 'Project User' }}
                  </span>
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
                  <button
                    @click="viewUser(user.ID)"
                    class="text-blue-600 hover:text-blue-900 mr-4"
                  >
                    View
                  </button>
                  <button
                    @click="removeUser(user)"
                    class="text-red-600 hover:text-red-900"
                  >
                    Remove
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Groups Tab -->
      <div v-if="activeTab === 'groups'">
        <div class="flex justify-between items-center mb-4">
          <h3 class="text-lg font-medium text-gray-900">Project Groups</h3>
          <button
            @click="showCreateGroupModal = true"
            class="btn"
          >
            Create Group
          </button>
        </div>

        <div v-if="groups.length === 0" class="text-center py-8 text-gray-500">
          No groups in this project
        </div>

        <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div
            v-for="group in groups"
            :key="group.ID"
            class="border rounded-lg p-4 hover:shadow-md transition-shadow"
          >
            <div class="flex justify-between items-start">
              <div>
                <h4 class="font-medium text-gray-900">{{ group.name }}</h4>
                <p class="text-sm text-gray-500">Created: {{ formatDate(group.created_at) }}</p>
              </div>
              <button
                @click="viewGroup(group.ID)"
                class="text-blue-600 hover:text-blue-900"
              >
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path>
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Permissions Tab (Group Permissions only) -->
      <div v-if="activeTab === 'permissions'">
        <div class="flex justify-between items-center mb-4">
          <h3 class="text-lg font-medium text-gray-900">Group Permissions</h3>
          <button
            @click="showCreatePermissionModal = true"
            class="btn"
          >
            Create Group Permission
          </button>
        </div>

        <div v-if="permissions.length === 0" class="text-center py-8 text-gray-500">
          No group permissions in this project
        </div>

        <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div
            v-for="permission in permissions"
            :key="permission.ID"
            class="border rounded-lg p-4"
          >
            <div class="flex justify-between items-start">
              <div class="flex-1">
                <div class="flex items-center gap-2 mb-2">
                  <span
                    :class="[
                      'px-2 py-1 text-xs font-semibold rounded',
                      permission.permissions === 'read' ? 'bg-blue-100 text-blue-800' :
                      permission.permissions === 'write' ? 'bg-yellow-100 text-yellow-800' :
                      permission.permissions === 'delete' ? 'bg-red-100 text-red-800' :
                      permission.permissions === 'admin' ? 'bg-purple-100 text-purple-800' :
                      'bg-gray-100 text-gray-800'
                    ]"
                  >
                    {{ permission.permissions.toUpperCase() }}
                  </span>
                  <span v-if="permission.group_name" class="px-2 py-1 text-xs bg-purple-100 text-purple-800 rounded">
                    Group
                  </span>
                </div>
                <h4 class="font-medium text-gray-900 mb-1">
                  {{ permission.entity_title || permission.entity_id }}
                </h4>
                <p class="text-sm text-gray-600" v-if="permission.item_id">
                  Item: {{ permission.item_id }}
                </p>
                <p class="text-xs text-gray-500 mt-2" v-if="permission.group_name">
                  Group: {{ permission.group_name }}
                </p>
              </div>
              <div class="flex items-center gap-2">
                <button
                  @click="editPermission(permission)"
                  class="text-blue-600 hover:text-blue-900"
                  title="Edit permission"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"></path>
                  </svg>
                </button>
                <button
                  @click="deletePermission(permission)"
                  class="text-red-600 hover:text-red-900"
                  title="Delete permission"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path>
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- User Permissions Tab -->
      <div v-if="activeTab === 'user-permissions'">
        <div class="flex justify-between items-center mb-4">
          <h3 class="text-lg font-medium text-gray-900">User Permissions</h3>
          <button
            @click="showCreateUserPermissionModal = true"
            class="btn"
          >
            Create User Permission
          </button>
        </div>

        <!-- Filters -->
        <div class="card mb-4">
          <div class="grid grid-cols-3 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">User</label>
              <select v-model="filterUserPermissionUserId" @change="loadUserPermissions" class="input w-full">
                <option value="">All Users</option>
                <option v-for="user in users" :key="user.ID" :value="user.ID">
                  {{ user.name }}
                </option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">Entity</label>
              <select v-model="filterUserPermissionEntityId" @change="loadUserPermissions" class="input w-full">
                <option value="">All Entities</option>
                <option v-for="entity in externalObjects" :key="entity.ID" :value="entity.ID">
                  {{ entity.title }}
                </option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">Permission Type</label>
              <select v-model="filterUserPermissionType" @change="loadUserPermissions" class="input w-full">
                <option value="">All Types</option>
                <option value="read">Read</option>
                <option value="write">Write</option>
                <option value="delete">Delete</option>
                <option value="admin">Admin</option>
              </select>
            </div>
          </div>
        </div>

        <div v-if="userPermissions.length === 0" class="text-center py-8 text-gray-500">
          No user permissions in this project
        </div>

        <div v-else class="overflow-x-auto">
          <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
              <tr>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">User</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Entity</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Item ID</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Permission</th>
                <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Created</th>
                <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
              <tr v-for="permission in userPermissions" :key="permission.ID">
                <td class="px-6 py-4 whitespace-nowrap">
                  <div class="text-sm font-medium text-gray-900">
                    {{ getUserName(permission.user_id) }}
                  </div>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <div class="text-sm text-gray-900">
                    {{ getEntityName(permission.entity_id) }}
                  </div>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <div class="text-sm text-gray-500">
                    {{ permission.item_id || '-' }}
                  </div>
                </td>
                <td class="px-6 py-4 whitespace-nowrap">
                  <span :class="getPermissionBadgeClass(permission.permissions)" class="px-2 py-1 text-xs font-semibold rounded-full">
                    {{ permission.permissions }}
                  </span>
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {{ formatDate(permission.created_at) }}
                </td>
                <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                  <button
                    @click="editUserPermission(permission)"
                    class="text-blue-600 hover:text-blue-900 mr-4"
                  >
                    Edit
                  </button>
                  <button
                    @click="deleteUserPermission(permission.ID)"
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

      <!-- External Objects Tab -->
      <div v-if="activeTab === 'external-objects'">
        <div class="flex justify-between items-center mb-4">
          <h3 class="text-lg font-medium text-gray-900">External Objects</h3>
          <button
            @click="showCreateExternalObjectModal = true"
            class="btn"
          >
            Create Object
          </button>
        </div>

        <div v-if="externalObjects.length === 0" class="text-center py-8 text-gray-500">
          No external objects in this project
        </div>

        <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div
            v-for="obj in externalObjects"
            :key="obj.ID"
            class="border rounded-lg p-4"
          >
            <div class="flex justify-between items-start">
              <div class="flex-1">
                <h4 class="font-medium text-gray-900">{{ obj.title }}</h4>
                <p class="text-sm text-gray-500 mb-2">Created: {{ formatDate(obj.created_at) }}</p>
                <pre v-if="obj.data" class="text-xs bg-gray-50 p-2 rounded overflow-x-auto">{{ JSON.stringify(obj.data, null, 2) }}</pre>
              </div>
              <div class="flex items-center gap-2 ml-2">
                <button
                  @click="editExternalObject(obj)"
                  class="text-blue-600 hover:text-blue-900"
                  title="Edit external object"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"></path>
                  </svg>
                </button>
                <button
                  @click="deleteExternalObject(obj)"
                  class="text-red-600 hover:text-red-900"
                  title="Delete external object"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path>
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
      <!-- Project Data Tab -->
      <div v-if="activeTab === 'project-data'">
        <div class="mb-4">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Project Data</h3>
          <div v-if="!project || !project.data || (typeof project.data === 'object' && Object.keys(project.data).length === 0)" class="text-center py-8 text-gray-500">
            No data is set for the project
          </div>
          <div v-else class="card">
            <pre class="text-sm bg-gray-50 p-4 rounded overflow-x-auto">{{ JSON.stringify(project.data, null, 2) }}</pre>
          </div>
        </div>
      </div>

      <!-- Authorization Requests Tab -->
      <div v-if="activeTab === 'authorization-requests'">
        <div class="mb-4">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Authorization Requests!!</h3>
          <div v-if="isLoadingAuthRequests" class="flex justify-center py-8">
            <svg class="animate-spin h-8 w-8 text-blue-600" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
          </div>
          <div v-else-if="!isLoadingAuthRequests && authorizationRequests.length === 0" class="text-center py-8 text-gray-500">
            No authorization requests found
          </div>
          <div v-else class="overflow-x-auto">
            <table class="min-w-full divide-y divide-gray-200">
              <thead class="bg-gray-50">
                <tr>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Verification ID</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Username</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Provider</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">2FA Status</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">User</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">IP Address</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Created</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Expires</th>
                </tr>
              </thead>
              <tbody class="bg-white divide-y divide-gray-200">
                <tr v-for="req in authorizationRequests" :key="req.ID" class="hover:bg-gray-50">
                  <td class="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-900">
                    {{ req.verification_id }}
                  </td>
                  <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {{ req.username }}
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
                  <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    <router-link
                      v-if="req.user_name && req.user_id"
                      :to="`/users/${req.user_id}`"
                      class="text-blue-600 hover:text-blue-800 hover:underline"
                    >
                      {{ req.user_name }}
                    </router-link>
                    <span v-else class="text-gray-500">N/A</span>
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

    <!-- Rotate Secret Confirmation Modal -->
    <div v-if="showRotateSecretModal" class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50" @click.self="showRotateSecretModal = false">
      <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
        <div class="mt-3">
          <div class="flex items-center gap-3 mb-4">
            <div class="flex-shrink-0 w-10 h-10 bg-amber-100 rounded-full flex items-center justify-center">
              <svg class="w-6 h-6 text-amber-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path>
              </svg>
            </div>
            <h3 class="text-lg font-medium text-gray-900">Rotate Project Secret</h3>
          </div>
          <div class="mb-4">
            <p class="text-sm text-gray-600 mb-3">
              Are you sure you want to rotate the project secret? This action will:
            </p>
            <ul class="list-disc list-inside text-sm text-gray-600 space-y-1 ml-4">
              <li>Invalidate the current project key</li>
              <li>Require all integrations to update their credentials</li>
              <li>Cannot be undone</li>
            </ul>
          </div>
          <div class="flex justify-end gap-3">
            <button
              @click="showRotateSecretModal = false"
              class="btn btn-secondary"
            >
              Cancel
            </button>
            <button
              @click="confirmRotateSecret"
              class="btn bg-amber-600 hover:bg-amber-700 text-white"
            >
              Rotate Secret
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Edit Project Modal -->
    <div
      v-if="showEditProjectModal"
      class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50"
      @click.self="showEditProjectModal = false"
    >
      <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white" @click.stop>
        <div class="mt-3">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Edit Project</h3>
          <form @submit.prevent="saveProject">
            <div class="mb-4">
              <label for="projectTitle" class="block text-sm font-medium text-gray-700 mb-2">
                Title <span class="text-red-500">*</span>
              </label>
              <input
                id="projectTitle"
                v-model="projectFormData.title"
                type="text"
                required
                minlength="1"
                class="input w-full"
                placeholder="Enter project title"
              />
              <p v-if="projectFormErrors.title" class="mt-1 text-sm text-red-600">
                {{ projectFormErrors.title }}
              </p>
            </div>
            <div class="mb-4">
              <label class="flex items-center">
                <input
                  v-model="projectFormData.active"
                  type="checkbox"
                  class="rounded border-gray-300 text-blue-600 shadow-sm focus:border-blue-300 focus:ring focus:ring-blue-200 focus:ring-opacity-50"
                />
                <span class="ml-2 text-sm text-gray-700">Active</span>
              </label>
            </div>
            <div class="flex justify-end space-x-2">
              <button
                type="button"
                @click="showEditProjectModal = false"
                class="btn-secondary"
              >
                Cancel
              </button>
              <button
                type="submit"
                :disabled="isSavingProject"
                class="btn disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <span v-if="isSavingProject">Saving...</span>
                <span v-else>Save</span>
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- Add User Modal -->
    <div
      v-if="showCreateUserModal"
      class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50"
      @click.self="showCreateUserModal = false"
    >
      <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white" @click.stop>
        <div class="mt-3">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Add User</h3>
          <form @submit.prevent="saveUser">
            <div class="mb-4">
              <label for="userName" class="block text-sm font-medium text-gray-700 mb-2">
                Name <span class="text-red-500">*</span>
              </label>
              <input
                id="userName"
                v-model="userFormData.name"
                type="text"
                required
                minlength="1"
                class="input w-full"
                placeholder="Enter user name"
              />
              <p v-if="userFormErrors.name" class="mt-1 text-sm text-red-600">
                {{ userFormErrors.name }}
              </p>
            </div>
            <div class="mb-4">
              <label for="userPassword" class="block text-sm font-medium text-gray-700 mb-2">
                Password <span class="text-red-500">*</span>
              </label>
              <input
                id="userPassword"
                v-model="userFormData.password"
                type="password"
                required
                minlength="6"
                class="input w-full"
                placeholder="Enter password (min 6 characters)"
              />
              <p v-if="userFormErrors.password" class="mt-1 text-sm text-red-600">
                {{ userFormErrors.password }}
              </p>
            </div>
            <div class="mb-4">
              <label class="flex items-center">
                <input
                  v-model="userFormData.active"
                  type="checkbox"
                  class="rounded border-gray-300 text-blue-600 shadow-sm focus:border-blue-300 focus:ring focus:ring-blue-200 focus:ring-opacity-50"
                />
                <span class="ml-2 text-sm text-gray-700">Active</span>
              </label>
            </div>
            <div class="flex justify-end space-x-2">
              <button
                type="button"
                @click="showCreateUserModal = false; resetUserForm()"
                class="btn-secondary"
              >
                Cancel
              </button>
              <button
                type="submit"
                :disabled="isSavingUser"
                class="btn disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <span v-if="isSavingUser">Creating...</span>
                <span v-else>Create</span>
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- Create/Edit User Permission Modal -->
    <div v-if="showCreateUserPermissionModal" class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50" @click.self="showCreateUserPermissionModal = false; editingUserPermission = null; userPermissionFormData = { user_id: '', entity_id: '', item_id: '', permissions: 'read' }">
      <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
        <div class="mt-3">
          <h3 class="text-lg font-medium text-gray-900 mb-4">
            {{ editingUserPermission ? 'Edit User Permission' : 'Create User Permission' }}
          </h3>
          <form @submit.prevent="saveUserPermission">
            <div class="mb-4">
              <label class="block text-sm font-medium text-gray-700 mb-1">User</label>
              <select v-model="userPermissionFormData.user_id" required class="input w-full">
                <option value="">Select User</option>
                <option v-for="user in users" :key="user.ID" :value="user.ID">
                  {{ user.name }}
                </option>
              </select>
            </div>
            <div class="mb-4">
              <label class="block text-sm font-medium text-gray-700 mb-1">Entity</label>
              <select v-model="userPermissionFormData.entity_id" required class="input w-full">
                <option value="">Select Entity</option>
                <option v-for="entity in externalObjects" :key="entity.ID" :value="entity.ID">
                  {{ entity.title }}
                </option>
              </select>
            </div>
            <div class="mb-4">
              <label class="block text-sm font-medium text-gray-700 mb-1">Item ID (optional)</label>
              <input
                v-model="userPermissionFormData.item_id"
                type="text"
                class="input w-full"
                placeholder="Leave empty for all items"
              />
            </div>
            <div class="mb-4">
              <label class="block text-sm font-medium text-gray-700 mb-1">Permission</label>
              <select v-model="userPermissionFormData.permissions" required class="input w-full">
                <option value="read">Read</option>
                <option value="write">Write</option>
                <option value="delete">Delete</option>
                <option value="admin">Admin</option>
              </select>
            </div>
            <div class="flex justify-end space-x-2">
              <button
                type="button"
                @click="showCreateUserPermissionModal = false; editingUserPermission = null; userPermissionFormData = { user_id: '', entity_id: '', item_id: '', permissions: 'read' }"
                class="btn btn-secondary"
              >
                Cancel
              </button>
              <button type="submit" class="btn">
                {{ editingUserPermission ? 'Update' : 'Create' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { projectApi, userPermissionApi } from '../api/models'
import { Project, User, UserGroup, Permission, ExternalObject, UserPermissions } from '../types'
import { UsersIcon } from '../components/icons'

const route = useRoute()
const router = useRouter()

const projectId = route.params.id as string

// Data
const project = ref<Project | null>(null)
const users = ref<User[]>([])
const groups = ref<UserGroup[]>([])
const permissions = ref<Permission[]>([])
const userPermissions = ref<UserPermissions[]>([])
const externalObjects = ref<ExternalObject[]>([])
const authorizationRequests = ref<AuthorizationRequest[]>([])
const isLoadingAuthRequests = ref(false)
const isLoading = ref(false)

// UI state
const activeTab = ref('users')
const showCreateUserModal = ref(false)
const showEditProjectModal = ref(false)
const showCreateGroupModal = ref(false)
const showCreatePermissionModal = ref(false)
const showCreateUserPermissionModal = ref(false)
const showCreateExternalObjectModal = ref(false)
const showRotateSecretModal = ref(false)
const editingUserPermission = ref<UserPermissions | null>(null)
const editingPermission = ref<Permission | null>(null)
const editingExternalObject = ref<ExternalObject | null>(null)

// Filters for user permissions
const filterUserPermissionUserId = ref<string>('')
const filterUserPermissionEntityId = ref<string>('')
const filterUserPermissionType = ref<string>('')

// Copy to clipboard state
const copiedTooltip = ref<string | null>(null)

// Form data for user permission
const userPermissionFormData = ref({
  user_id: '',
  entity_id: '',
  item_id: '',
  permissions: 'read'
})

// Form data for project editing
const projectFormData = ref({
  title: '',
  active: true
})
const projectFormErrors = ref({
  title: ''
})
const isSavingProject = ref(false)

// Form data for user creation
const userFormData = ref({
  name: '',
  password: '',
  active: true
})
const userFormErrors = ref({
  name: '',
  password: ''
})
const isSavingUser = ref(false)

const tabs = [
  { id: 'users', name: 'Users' },
  { id: 'groups', name: 'Groups' },
  { id: 'permissions', name: 'Permissions' },
  { id: 'user-permissions', name: 'User Permissions' },
  { id: 'external-objects', name: 'External Objects' },
  { id: 'project-data', name: 'Project Data' },
  { id: 'authorization-requests', name: 'Authorization Requests' },
]

// Methods
const loadProject = async () => {
  try {
    isLoading.value = true
    const projectData = await projectApi.getWithDetails(projectId)
    project.value = projectData

    // Load related data
    try {
      // Load basic project data and data for default tab (users)
      const [usersData, groupsData, externalObjectsData] = await Promise.all([
        projectApi.getUsers(projectId).catch(err => {
          console.error('Failed to load users:', err)
          return []
        }),
        projectApi.getGroups(projectId).catch(err => {
          console.error('Failed to load groups:', err)
          return []
        }),
        projectApi.getExternalObjects(projectId).catch(err => {
          console.error('Failed to load external objects:', err)
          return []
        }),
      ])

      users.value = usersData || []
      groups.value = groupsData || []
      externalObjects.value = externalObjectsData || []
      
      // Load data only for the active tab
      if (activeTab.value === 'permissions') {
        await loadGroupPermissions()
      } else if (activeTab.value === 'user-permissions') {
        await loadUserPermissions()
      } else if (activeTab.value === 'authorization-requests') {
        await loadAuthorizationRequests()
      }
    } catch (error) {
      console.error('Failed to load related data:', error)
    }
  } catch (error) {
    console.error('Failed to load project:', error)
  } finally {
    isLoading.value = false
  }
}

const viewUser = (userId: string) => {
  router.push(`/users/${userId}`)
}

const viewGroup = (groupId: string) => {
  // Could navigate to group detail page
  console.log('View group:', groupId)
}

const removeUser = async (user: User) => {
  if (confirm(`Remove ${user.name} from this project?`)) {
    try {
      await projectApi.deleteUser(projectId, user.ID)
      loadProject()
    } catch (error) {
      console.error('Failed to remove user:', error)
    }
  }
}

const editPermission = (permission: Permission) => {
  editingPermission.value = permission
  showCreatePermissionModal.value = true
}

const deletePermission = async (permission: Permission) => {
  if (confirm(`Delete permission "${permission.permissions}" for entity "${permission.entity_id}"?`)) {
    try {
      await projectApi.deletePermission(projectId, permission.ID)
      await loadGroupPermissions() // Reload only group permissions
      await loadProject() // Reload project stats
    } catch (error) {
      console.error('Failed to delete permission:', error)
    }
  }
}

const editExternalObject = (obj: ExternalObject) => {
  editingExternalObject.value = obj
  showCreateExternalObjectModal.value = true
}

const deleteExternalObject = async (obj: ExternalObject) => {
  if (confirm(`Delete external object "${obj.title}"?`)) {
    try {
      await projectApi.deleteExternalObject(projectId, obj.ID)
      loadProject()
    } catch (error) {
      console.error('Failed to delete external object:', error)
    }
  }
}

const rotateSecret = async () => {
  showRotateSecretModal.value = true
}

const confirmRotateSecret = async () => {
  try {
    await projectApi.rotateSecret(projectId)
    showRotateSecretModal.value = false
    // Reload project to show new secret
    await loadProject()
  } catch (error) {
    console.error('Failed to rotate secret:', error)
    alert('Failed to rotate project secret')
  }
}

const editProject = () => {
  if (project.value) {
    projectFormData.value = {
      title: project.value.title,
      active: project.value.active !== false
    }
    projectFormErrors.value = { title: '' }
    showEditProjectModal.value = true
  }
}

const saveProject = async () => {
  // Validate form
  projectFormErrors.value = { title: '' }
  
  if (!projectFormData.value.title || projectFormData.value.title.trim().length === 0) {
    projectFormErrors.value.title = 'Title is required'
    return
  }
  
  if (projectFormData.value.title.trim().length < 1) {
    projectFormErrors.value.title = 'Title must be at least 1 character'
    return
  }
  
  isSavingProject.value = true
  try {
    const updatedProject = await projectApi.update(projectId, {
      title: projectFormData.value.title.trim(),
      active: projectFormData.value.active
    })
    project.value = updatedProject
    showEditProjectModal.value = false
    await loadProject() // Reload to refresh stats
  } catch (error: any) {
    console.error('Failed to update project:', error)
    if (error.response?.data?.detail) {
      alert(`Failed to update project: ${error.response.data.detail}`)
    } else {
      alert('Failed to update project')
    }
  } finally {
    isSavingProject.value = false
  }
}

const resetUserForm = () => {
  userFormData.value = {
    name: '',
    password: '',
    active: true
  }
  userFormErrors.value = {
    name: '',
    password: ''
  }
}

const saveUser = async () => {
  // Validate form
  userFormErrors.value = { name: '', password: '' }
  let hasErrors = false
  
  if (!userFormData.value.name || userFormData.value.name.trim().length === 0) {
    userFormErrors.value.name = 'Name is required'
    hasErrors = true
  }
  
  if (!userFormData.value.password || userFormData.value.password.length < 6) {
    userFormErrors.value.password = 'Password must be at least 6 characters'
    hasErrors = true
  }
  
  if (hasErrors) {
    return
  }
  
  isSavingUser.value = true
  try {
    const newUser = await projectApi.createUser(projectId, {
      name: userFormData.value.name.trim(),
      password: userFormData.value.password,
      active: userFormData.value.active
    })
    showCreateUserModal.value = false
    resetUserForm()
    await loadProject() // Reload to refresh users list and stats
  } catch (error: any) {
    console.error('Failed to create user:', error)
    if (error.response?.data?.detail) {
      alert(`Failed to create user: ${error.response.data.detail}`)
    } else {
      alert('Failed to create user')
    }
  } finally {
    isSavingUser.value = false
  }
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

// User Permissions methods
const loadUserPermissions = async () => {
  try {
    // Use API method that returns only user permissions
    const allPermissions = await userPermissionApi.getForProject(projectId)
    // Apply filters
    userPermissions.value = allPermissions.filter((p: UserPermissions) => {
      if (filterUserPermissionUserId.value && p.user_id !== filterUserPermissionUserId.value) return false
      if (filterUserPermissionEntityId.value && p.entity_id !== filterUserPermissionEntityId.value) return false
      if (filterUserPermissionType.value && p.permissions !== filterUserPermissionType.value) return false
      return true
    })
  } catch (error) {
    console.error('Failed to load user permissions:', error)
    userPermissions.value = []
  }
}

const getUserName = (userId: string) => {
  const user = users.value.find(u => u.ID === userId)
  return user?.name || userId
}

const getEntityName = (entityId: string) => {
  const entity = externalObjects.value.find(e => e.ID === entityId)
  return entity?.title || entityId
}

const getPermissionBadgeClass = (permission: string) => {
  const classes: Record<string, string> = {
    read: 'bg-blue-100 text-blue-800',
    write: 'bg-yellow-100 text-yellow-800',
    delete: 'bg-red-100 text-red-800',
    admin: 'bg-purple-100 text-purple-800'
  }
  return classes[permission] || 'bg-gray-100 text-gray-800'
}

const editUserPermission = (permission: UserPermissions) => {
  editingUserPermission.value = permission
  userPermissionFormData.value = {
    user_id: permission.user_id,
    entity_id: permission.entity_id,
    item_id: permission.item_id || '',
    permissions: permission.permissions
  }
  showCreateUserPermissionModal.value = true
}

const closeUserPermissionModal = () => {
  showCreateUserPermissionModal.value = false
  editingUserPermission.value = null
  userPermissionFormData.value = {
    user_id: '',
    entity_id: '',
    item_id: '',
    permissions: 'read'
  }
}

const deleteUserPermission = async (permissionId: string) => {
  if (!confirm('Are you sure you want to delete this user permission?')) return
  
  try {
    await userPermissionApi.delete(projectId, permissionId)
    await loadUserPermissions()
    await loadProject() // Reload project to update stats
  } catch (error) {
    console.error('Failed to delete user permission:', error)
    alert('Failed to delete user permission')
  }
}

const saveUserPermission = async () => {
  try {
    if (editingUserPermission.value) {
      await userPermissionApi.update(projectId, editingUserPermission.value.ID, userPermissionFormData.value)
    } else {
      await userPermissionApi.create(projectId, userPermissionFormData.value)
    }
    closeUserPermissionModal()
    await loadUserPermissions()
    await loadProject() // Reload project to update stats
  } catch (error) {
    console.error('Failed to save user permission:', error)
    alert('Failed to save user permission')
  }
}

// Load group permissions
const loadGroupPermissions = async () => {
  try {
    const permissionsData = await projectApi.getGroupPermissions(projectId).catch(err => {
      console.error('Failed to load group permissions:', err)
      return []
    })
    permissions.value = permissionsData || []
  } catch (error) {
    console.error('Failed to load group permissions:', error)
    permissions.value = []
  }
}

// Watch for tab changes to reload filtered data
const loadAuthorizationRequests = async () => {
  try {
    isLoadingAuthRequests.value = true
    const requests = await projectApi.getAuthorizationRequests(projectId, {
      limit: 1000,
      sort_by: 'created_at',
      order: 'desc'
    })
    authorizationRequests.value = requests || []
  } catch (error) {
    console.error('Failed to load authorization requests:', error)
    authorizationRequests.value = []
  } finally {
    isLoadingAuthRequests.value = false
  }
}

watch(activeTab, (newTab) => {
  if (newTab === 'permissions') {
    loadGroupPermissions()
  } else if (newTab === 'user-permissions') {
    loadUserPermissions()
  } else if (newTab === 'authorization-requests') {
    loadAuthorizationRequests()
  }
})

onMounted(() => {
  loadProject()
})
</script>
