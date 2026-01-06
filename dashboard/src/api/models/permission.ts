import { BaseApiModel } from '../base'
import { Permission } from '../../types'

export class PermissionApi extends BaseApiModel<Permission> {
  constructor() {
    super('/api/internal/projects')
  }

  // Create permission in project
  async createInProject(projectId: string, data: { name: string; description?: string }): Promise<Permission> {
    const response = await this.api.post<Permission>(`${this.endpoint}/${projectId}/permissions`, data)
    return response.data
  }

  // Update permission in project
  async updateInProject(projectId: string, permissionId: string, data: Partial<Permission>): Promise<Permission> {
    const response = await this.api.put<Permission>(`${this.endpoint}/${projectId}/permissions/${permissionId}`, data)
    return response.data
  }

  // Delete permission from project
  async deleteFromProject(projectId: string, permissionId: string): Promise<void> {
    await this.api.delete(`${this.endpoint}/${projectId}/permissions/${permissionId}`)
  }

  // Get permissions for project
  async getForProject(projectId: string, params?: { entity_id?: string; group_id?: string; permission_type?: string; limit?: number }): Promise<Permission[]> {
    const queryParams = new URLSearchParams()
    if (params?.entity_id) queryParams.append('entity_id', params.entity_id)
    if (params?.group_id) queryParams.append('group_id', params.group_id)
    if (params?.permission_type) queryParams.append('permission_type', params.permission_type)
    if (params?.limit) queryParams.append('limit', params.limit.toString())
    
    const queryString = queryParams.toString()
    const url = `${this.endpoint}/${projectId}/permissions${queryString ? '?' + queryString : ''}`
    const response = await this.api.get<Permission[]>(url)
    return response.data
  }

  // Get all permissions (master admin)
  async getAll(params?: { 
    project_id?: string; 
    permissions?: string; 
    permission_type?: string; 
    search?: string;
    sort_by?: string; 
    order?: 'asc' | 'desc';
    skip?: number;
    limit?: number;
  }): Promise<Permission[]> {
    const queryParams = new URLSearchParams()
    if (params?.project_id) queryParams.append('project_id', params.project_id)
    if (params?.permissions) queryParams.append('permissions', params.permissions)
    if (params?.permission_type) queryParams.append('permission_type', params.permission_type)
    if (params?.search) queryParams.append('search', params.search)
    if (params?.sort_by) queryParams.append('sort_by', params.sort_by)
    if (params?.order) queryParams.append('order', params.order)
    if (params?.skip) queryParams.append('skip', params.skip.toString())
    if (params?.limit) queryParams.append('limit', params.limit.toString())
    
    const queryString = queryParams.toString()
    const url = `/api/internal/permissions${queryString ? '?' + queryString : ''}`
    const response = await this.api.get<Permission[]>(url)
    return response.data
  }
}

export const permissionApi = new PermissionApi()
