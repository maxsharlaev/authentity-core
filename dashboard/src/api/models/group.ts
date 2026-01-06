import { BaseApiModel } from '../base'
import { UserGroup, GroupWithDetails, User, Permission } from '../../types'

export class GroupApi extends BaseApiModel<UserGroup> {
  constructor() {
    super('/api/internal/projects')
  }

  // Get group with details
  async getWithDetails(projectId: string, groupId: string): Promise<GroupWithDetails> {
    const group = await this.api.get<UserGroup>(`${this.endpoint}/${projectId}/groups/${groupId}`)

    // Get group users
    const usersResponse = await this.api.get<{ items: User[] }>(`${this.endpoint}/${projectId}/groups/${groupId}/users`)
    const users = usersResponse.data.items

    // Get group permissions
    const permissionsResponse = await this.api.get<{ items: Permission[] }>(`${this.endpoint}/${projectId}/groups/${groupId}/permissions`)
    const permissions = permissionsResponse.data.items

    return {
      ...group.data,
      users_count: users.length,
      permissions_count: permissions.length,
      users,
      permissions,
    }
  }

  // Add user to group
  async addUser(projectId: string, groupId: string, userId: string): Promise<void> {
    await this.api.post(`${this.endpoint}/${projectId}/groups/${groupId}/users/${userId}`)
  }

  // Remove user from group
  async removeUser(projectId: string, groupId: string, userId: string): Promise<void> {
    await this.api.delete(`${this.endpoint}/${projectId}/groups/${groupId}/users/${userId}`)
  }

  // Get group users
  async getUsers(projectId: string, groupId: string): Promise<User[]> {
    const response = await this.api.get<User[]>(`${this.endpoint}/${projectId}/groups/${groupId}/users`)
    return Array.isArray(response.data) ? response.data : []
  }

  // Get group permissions
  async getPermissions(projectId: string, groupId: string): Promise<Permission[]> {
    const response = await this.api.get<Permission[]>(`${this.endpoint}/${projectId}/groups/${groupId}/permissions`)
    return Array.isArray(response.data) ? response.data : []
  }

  // Get all groups (master admin only)
  async getAll(params?: { project_id?: string; search?: string; active?: boolean; skip?: number; limit?: number; sort_by?: string; order?: 'asc' | 'desc' }): Promise<UserGroup[]> {
    const response = await this.api.get<UserGroup[]>('/api/internal/groups', params)
    return Array.isArray(response.data) ? response.data : []
  }

  // Get single group
  async get(projectId: string, groupId: string): Promise<UserGroup> {
    const response = await this.api.get<UserGroup>(`${this.endpoint}/${projectId}/groups/${groupId}`)
    return response.data
  }

  // Get groups for project
  async getForProject(projectId: string, params?: { search?: string; active?: boolean; sort_by?: string; order?: 'asc' | 'desc' }): Promise<UserGroup[]> {
    const response = await this.api.get<UserGroup[]>(`${this.endpoint}/${projectId}/groups`, params)
    return Array.isArray(response.data) ? response.data : []
  }
}

export const groupApi = new GroupApi()
