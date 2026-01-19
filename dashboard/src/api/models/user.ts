import { BaseApiModel } from '../base'
import { User, UserWithProjects, Project, Permission, UserGroup } from '../../types'

export class UserApi extends BaseApiModel<User> {
  constructor() {
    super('/api/internal/users')
  }

  // Override list to use different endpoint for project users
  async listAll(): Promise<User[]> {
    const response = await this.api.get<{ items: User[] }>(this.endpoint)
    return response.data.items
  }

  // Create zero-user (master key required)
  async createZeroUser(data: { name: string; password: string }): Promise<User> {
    return this.create(data)
  }

  // Get user with related data
  async getWithDetails(id: string): Promise<UserWithProjects> {
    const user = await this.get(id)

    // Get user's projects, permissions, and groups in parallel
    const [projects, permissions, groups] = await Promise.all([
      this.getProjects(id).catch(() => []),
      this.getPermissions(id).catch(() => []),
      this.getGroups(id).catch(() => []),
    ])

    return {
      ...user,
      projects,
      permissions,
      groups,
    }
  }

  // Add user to project
  async addToProject(userId: string, projectId: string): Promise<void> {
    await this.api.post(`/api/internal/projects/${projectId}/users/${userId}`)
  }

  // Remove user from project
  async removeFromProject(userId: string, projectId: string): Promise<void> {
    await this.api.delete(`/api/internal/projects/${projectId}/users/${userId}`)
  }

  // Get user's projects
  async getProjects(userId: string): Promise<Project[]> {
    const response = await this.api.get<Project[]>(`${this.endpoint}/${userId}/projects`)
    return response.data
  }

  // Get user's permissions
  async getPermissions(userId: string): Promise<Permission[]> {
    const response = await this.api.get<Permission[]>(`${this.endpoint}/${userId}/permissions`)
    return response.data
  }

  // Get user's groups
  async getGroups(userId: string): Promise<UserGroup[]> {
    const response = await this.api.get<UserGroup[]>(`${this.endpoint}/${userId}/groups`)
    return response.data
  }

  // Get projects owned by user
  async getOwnedProjects(userId: string): Promise<Project[]> {
    const response = await this.api.get<Project[]>(`${this.endpoint}/${userId}/owned-projects`)
    return response.data
  }

  // Get user's tokens
  async getTokens(userId: string): Promise<UserToken[]> {
    const response = await this.api.get<UserToken[]>(`${this.endpoint}/${userId}/tokens`)
    return response.data
  }

  // Get user's authorization requests
  async getAuthorizationRequests(
    userId: string,
    params?: {
      status?: string;
      provider_type?: string;
      sort_by?: string;
      order?: 'asc' | 'desc';
      skip?: number;
      limit?: number;
    }
  ): Promise<AuthorizationRequest[]> {
    const queryParams = new URLSearchParams()
    if (params?.status) queryParams.append('status', params.status)
    if (params?.provider_type) queryParams.append('provider_type', params.provider_type)
    if (params?.sort_by) queryParams.append('sort_by', params.sort_by)
    if (params?.order) queryParams.append('order', params.order)
    if (params?.skip) queryParams.append('skip', params.skip.toString())
    if (params?.limit) queryParams.append('limit', params.limit.toString())
    
    const queryString = queryParams.toString()
    const url = `${this.endpoint}/${userId}/authorization-requests${queryString ? '?' + queryString : ''}`
    const response = await this.api.get<AuthorizationRequest[]>(url)
    return response.data
  }
}

export const userApi = new UserApi()
