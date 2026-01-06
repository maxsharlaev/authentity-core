import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '../api/models'
import { LoginRequest, LoginResponse, User } from '../types'
import { apiClient } from '../api/api'

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
}

export type AuthStore = ReturnType<typeof useAuthStore>

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(null)
  const isLoading = ref(false)

  const isAuthenticated = computed(() => !!token.value && !!user.value)

  const isMasterAdmin = computed(() => {
    return localStorage.getItem('is_master_admin') === 'true' &&
           !!import.meta.env.VITE_MASTER_KEY
  })

  // Initialize auth state from localStorage
  const initializeAuth = () => {
    const storedToken = localStorage.getItem('auth_token')
    const storedUser = localStorage.getItem('auth_user')
    const isMasterAdmin = localStorage.getItem('is_master_admin') === 'true'

    if (storedToken && storedUser) {
      try {
        token.value = storedToken
        user.value = JSON.parse(storedUser)

        // For master admin, use master key; for regular users, use stored token
        if (isMasterAdmin && import.meta.env.VITE_MASTER_KEY) {
          apiClient.setAuthToken(import.meta.env.VITE_MASTER_KEY)
        } else {
          apiClient.setAuthToken(storedToken)
        }
      } catch (error) {
        // Invalid stored data, clear it
        clearAuth()
      }
    }
  }

  // Login
  const login = async (credentials: LoginRequest): Promise<void> => {
    isLoading.value = true
    try {
      const response: LoginResponse = await authApi.login(credentials)

      token.value = response.access_token
      user.value = response.user

      // Store in localStorage
      localStorage.setItem('auth_token', response.access_token)
      localStorage.setItem('auth_user', JSON.stringify(response.user))

      // Set token in API client
      apiClient.setAuthToken(response.access_token)
    } catch (error) {
      throw error
    } finally {
      isLoading.value = false
    }
  }

  // Logout
  const logout = async (): Promise<void> => {
    try {
      // For master admin, we don't need to call logout API
      // Master key is not a token that needs to be revoked
      if (!isMasterAdmin.value) {
        // Regular user logout - revoke token via external API
        await authApi.logout()
      }
    } catch (error) {
      // Ignore logout errors
      console.warn('Logout error:', error)
    } finally {
      clearAuth()
    }
  }

  // Clear auth data
  const clearAuth = () => {
    user.value = null
    token.value = null

    localStorage.removeItem('auth_token')
    localStorage.removeItem('auth_user')
    localStorage.removeItem('is_master_admin')

    apiClient.clearAuthToken()
  }

  // Refresh user data
  const refreshUser = async (): Promise<void> => {
    if (!token.value) return

    try {
      const userData = await authApi.getMe()
      user.value = userData
      localStorage.setItem('auth_user', JSON.stringify(userData))
    } catch (error) {
      // Token might be invalid
      clearAuth()
      throw error
    }
  }

  // Check if user has permission
  const checkPermission = async (entityId: string, requiredPermission: string, itemId?: string): Promise<boolean> => {
    if (!token.value) return false

    try {
      const result = await authApi.checkPermission({
        entity_id: entityId,
        item_id: itemId,
        required_permission: requiredPermission,
      })
      return result.has_permission
    } catch (error) {
      return false
    }
  }

  // Get user permissions
  const getPermissions = async (entityId?: string): Promise<string[]> => {
    if (!token.value) return []

    try {
      return await authApi.getMyPermissions(entityId ? { entity_id: entityId } : undefined)
    } catch (error) {
      return []
    }
  }

  // Master login using master key
  const masterLogin = async (): Promise<void> => {
    const masterKey = import.meta.env.VITE_MASTER_KEY
    if (!masterKey) {
      throw new Error('Master key not configured')
    }

    isLoading.value = true
    try {
      // Use master key directly as bearer token for internal API
      apiClient.setAuthToken(masterKey)

      // Get master admin info from internal API (not from /api/v1/auth/me)
      const userData = await authApi.getMasterAdminInfo()

      // For master login, we'll create a special token structure
      // Since master key is not a JWT token, we'll store it as a special case
      token.value = `master_${Date.now()}` // Special marker for master login
      user.value = {
        ...userData,
        is_master_admin: true // Mark as master admin
      }

      // Store in localStorage with special marker
      localStorage.setItem('auth_token', token.value)
      localStorage.setItem('auth_user', JSON.stringify(user.value))
      localStorage.setItem('is_master_admin', 'true')

    } catch (error) {
      clearAuth()
      throw error
    } finally {
      isLoading.value = false
    }
  }

  return {
    // State
    user,
    token,
    isAuthenticated,
    isLoading,
    isMasterAdmin,

    // Actions
    initializeAuth,
    login,
    logout,
    clearAuth,
    refreshUser,
    checkPermission,
    getPermissions,
    masterLogin,
  }
})
