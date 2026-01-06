import { BaseApiModel } from '../base'
import { UserPermissions } from '../../types'

export class UserPermissionApi extends BaseApiModel<UserPermissions> {
  constructor() {
    super('/api/internal/projects')
  }

  // Get user permissions for project
  async getForProject(projectId: string, skip: number = 0, limit: number = 100): Promise<UserPermissions[]> {
    const response = await this.api.get<UserPermissions[]>(
      `${this.endpoint}/${projectId}/permissions?permission_type=user&skip=${skip}&limit=${limit}`
    )
    return response.data
  }

  // Get user permissions by user_id
  async getByUserId(projectId: string, userId: string): Promise<UserPermissions[]> {
    const response = await this.api.get<UserPermissions[]>(
      `${this.endpoint}/${projectId}/permissions?permission_type=user&user_id=${userId}`
    )
    return response.data
  }

  // Create user permission
  async create(projectId: string, data: {
    user_id: string
    entity_id: string
    item_id?: string | null
    permissions: string
  }): Promise<UserPermissions> {
    const response = await this.api.post<UserPermissions>(
      `${this.endpoint}/${projectId}/permissions`,
      data
    )
    return response.data
  }

  // Update user permission
  async update(projectId: string, permissionId: string, data: Partial<UserPermissions>): Promise<UserPermissions> {
    const response = await this.api.put<UserPermissions>(
      `${this.endpoint}/${projectId}/permissions/${permissionId}`,
      data
    )
    return response.data
  }

  // Delete user permission
  async delete(projectId: string, permissionId: string): Promise<void> {
    await this.api.delete(`${this.endpoint}/${projectId}/permissions/${permissionId}`)
  }
}

export const userPermissionApi = new UserPermissionApi()

