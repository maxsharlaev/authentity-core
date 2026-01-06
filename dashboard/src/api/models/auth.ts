import { apiClient } from '../api'
import { LoginRequest, LoginResponse, User } from '../../types'

export class AuthApi {
  private api = apiClient

  // Login with project secret
  async login(data: LoginRequest): Promise<LoginResponse> {
    const response = await this.api.post<LoginResponse>('/api/v1/auth/login', data)
    return response.data
  }

  // Logout
  async logout(): Promise<void> {
    await this.api.post('/api/v1/auth/logout')
  }

  // Get current user info
  async getMe(): Promise<User> {
    const response = await this.api.get<User>('/api/v1/auth/me')
    return response.data
  }

  // Check permission
  async checkPermission(data: { entity_id: string; item_id?: string; required_permission: string }): Promise<{ has_permission: boolean }> {
    const response = await this.api.post<{ has_permission: boolean }>('/api/v1/permissions/check', data)
    return response.data
  }

  // Get user permissions
  async getMyPermissions(params?: { entity_id?: string }): Promise<string[]> {
    const response = await this.api.get<{ permissions: string[] }>('/api/v1/permissions/me', params)
    return response.data.permissions
  }

  // Master admin methods (using internal API)
  async getMasterAdminInfo(): Promise<User> {
    const response = await this.api.get<User>('/api/internal/users/master-info')
    return response.data
  }

  async getAllProjects() {
    const response = await this.api.get<{ items: any[]; total: number; page: number; limit: number; totalPages: number }>('/api/internal/projects', { limit: 1000 })
    return response.data.items
  }

  async getAllUsers(params?: { project_id?: string; active?: boolean; search?: string; sort_by?: string; order?: 'asc' | 'desc' }) {
    const response = await this.api.get<any[]>('/api/internal/users', { limit: 1000, ...params })
    return Array.isArray(response.data) ? response.data : []
  }

  async createProject(data: { title: string }) {
    const response = await this.api.post('/api/internal/projects', data)
    return response.data
  }

  async deleteProject(projectId: string) {
    await this.api.delete(`/api/internal/projects/${projectId}`)
  }

  async createZeroUser(data: { name: string; password: string }) {
    const response = await this.api.post('/api/internal/users', data)
    return response.data
  }
}

export const authApi = new AuthApi()
