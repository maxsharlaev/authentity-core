import { BaseApiModel } from '../base'
import { ExternalObject } from '../../types'

export class ExternalObjectApi extends BaseApiModel<ExternalObject> {
  constructor() {
    super('/api/internal/projects')
  }

  // Create external object in project
  async createInProject(projectId: string, data: { name: string; type: string; data?: Record<string, any> }): Promise<ExternalObject> {
    const response = await this.api.post<ExternalObject>(`${this.endpoint}/${projectId}/external-objects`, data)
    return response.data
  }

  // Update external object in project
  async updateInProject(projectId: string, objectId: string, data: Partial<ExternalObject>): Promise<ExternalObject> {
    const response = await this.api.put<ExternalObject>(`${this.endpoint}/${projectId}/external-objects/${objectId}`, data)
    return response.data
  }

  // Delete external object from project
  async deleteFromProject(projectId: string, objectId: string): Promise<void> {
    await this.api.delete(`${this.endpoint}/${projectId}/external-objects/${objectId}`)
  }

  // Get external objects for project
  async getForProject(projectId: string): Promise<ExternalObject[]> {
    const response = await this.api.get<ExternalObject[]>(`${this.endpoint}/${projectId}/external-objects`)
    return Array.isArray(response.data) ? response.data : []
  }

  // Get all external objects (master admin only)
  async getAll(params?: { project_id?: string; search?: string; skip?: number; limit?: number; sort_by?: string; order?: 'asc' | 'desc' }): Promise<ExternalObject[]> {
    const response = await this.api.get<ExternalObject[]>('/api/internal/external-objects', params)
    return Array.isArray(response.data) ? response.data : []
  }

  // Get single external object
  async get(projectId: string, objectId: string): Promise<ExternalObject> {
    const response = await this.api.get<ExternalObject>(`${this.endpoint}/${projectId}/external-objects/${objectId}`)
    return response.data
  }
}

export const externalObjectApi = new ExternalObjectApi()
