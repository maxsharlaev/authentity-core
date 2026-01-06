import { BaseApiModel } from '../base'
import { Project, ProjectWithDetails, User, UserGroup, Permission, ExternalObject } from '../../types'

export class ProjectApi extends BaseApiModel<Project> {
  constructor() {
    super('/api/internal/projects')
  }

  // Create project (master key required)
  async createProject(data: { title: string; description?: string }): Promise<Project> {
    return this.create(data)
  }

  // Get project with details
  async getWithDetails(id: string): Promise<ProjectWithDetails> {
    const project = await this.get(id)
    
    // Project already contains stats from API (users_count, groups_count, permissions_count, user_permissions_count)
    return project as ProjectWithDetails
  }

  // Get project users
  async getUsers(projectId: string): Promise<User[]> {
    const response = await this.api.get<User[]>(`${this.endpoint}/${projectId}/users`)
    return response.data
  }

  // Create user in project (project key required)
  async createUser(projectId: string, data: { name: string; password: string; active?: boolean }): Promise<User> {
    const response = await this.api.post<User>(`${this.endpoint}/${projectId}/users`, data)
    return response.data
  }

  // Update user in project
  async updateUser(projectId: string, userId: string, data: Partial<User>): Promise<User> {
    const response = await this.api.put<User>(`${this.endpoint}/${projectId}/users/${userId}`, data)
    return response.data
  }

  // Delete user from project
  async deleteUser(projectId: string, userId: string): Promise<void> {
    await this.api.delete(`${this.endpoint}/${projectId}/users/${userId}`)
  }

  // Get project groups
  async getGroups(projectId: string): Promise<UserGroup[]> {
    const response = await this.api.get<UserGroup[]>(`${this.endpoint}/${projectId}/groups`)
    return response.data
  }

  // Create group in project
  async createGroup(projectId: string, data: { name: string; description?: string }): Promise<UserGroup> {
    const response = await this.api.post<UserGroup>(`${this.endpoint}/${projectId}/groups`, data)
    return response.data
  }

  // Get project permissions
  async getPermissions(projectId: string): Promise<Permission[]> {
    const response = await this.api.get<Permission[]>(`${this.endpoint}/${projectId}/permissions`)
    return response.data
  }

  // Get only group permissions for a project
  async getGroupPermissions(projectId: string): Promise<Permission[]> {
    const response = await this.api.get<Permission[]>(`${this.endpoint}/${projectId}/permissions?permission_type=group`)
    return response.data
  }

  // Create permission in project
  async createPermission(projectId: string, data: { name: string; description?: string }): Promise<Permission> {
    const response = await this.api.post<Permission>(`${this.endpoint}/${projectId}/permissions`, data)
    return response.data
  }

  // Get project external objects
  async getExternalObjects(projectId: string): Promise<ExternalObject[]> {
    const response = await this.api.get<ExternalObject[]>(`${this.endpoint}/${projectId}/external-objects`)
    return response.data
  }

  // Create external object in project
  async createExternalObject(projectId: string, data: { name: string; type: string; data?: Record<string, any> }): Promise<ExternalObject> {
    const response = await this.api.post<ExternalObject>(`${this.endpoint}/${projectId}/external-objects`, data)
    return response.data
  }

  // Rotate project secret
  async rotateSecret(projectId: string): Promise<{ secret: string }> {
    const response = await this.api.post<{ secret: string }>(`${this.endpoint}/${projectId}/rotate`)
    return response.data
  }

  // Update project
  async update(projectId: string, data: { title: string; active?: boolean }): Promise<Project> {
    const response = await this.api.put<Project>(`${this.endpoint}/${projectId}`, data)
    return response.data
  }
}

export const projectApi = new ProjectApi()
