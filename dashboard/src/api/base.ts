import { apiClient, ApiResponse, PaginatedResponse, ApiError } from './api'

export interface BaseEntity {
  ID: string
  created_at?: string
  updated_at?: string
}

export interface ListParams {
  skip?: number
  limit?: number
  search?: string
  sort_by?: string
  order?: 'asc' | 'desc'
  // Legacy support for 'page' parameter (converts to skip)
  page?: number
  // Legacy support for 'sort' parameter (converts to sort_by)
  sort?: string
  // Additional filters (for permissions, users, etc.)
  project_id?: string
  user_id?: string
  group_id?: string
  entity_id?: string
  permissions?: string
  owner_id?: string
}

export abstract class BaseApiModel<T extends BaseEntity> {
  protected endpoint: string
  protected api = apiClient

  constructor(endpoint: string) {
    this.endpoint = endpoint
  }

  async list(params: ListParams = {}): Promise<PaginatedResponse<T>> {
    try {
      // Convert legacy parameters to new format
      const apiParams: Record<string, any> = { ...params }
      
      // Convert 'page' to 'skip' if provided
      if (params.page !== undefined && params.skip === undefined) {
        const limit = params.limit || 100
        apiParams.skip = (params.page - 1) * limit
        delete apiParams.page
      }
      
      // Convert 'sort' to 'sort_by' if provided
      if (params.sort !== undefined && params.sort_by === undefined) {
        apiParams.sort_by = params.sort
        delete apiParams.sort
      }
      
      const response = await this.api.get<PaginatedResponse<T>>(this.endpoint, apiParams)
      return response.data
    } catch (error) {
      throw this.handleError(error)
    }
  }

  async get(id: string): Promise<T> {
    try {
      const response = await this.api.get<T>(`${this.endpoint}/${id}`)
      return response.data
    } catch (error) {
      throw this.handleError(error)
    }
  }

  async create(data: Partial<T>): Promise<T> {
    try {
      const response = await this.api.post<T>(this.endpoint, data)
      return response.data
    } catch (error) {
      throw this.handleError(error)
    }
  }

  async update(id: string, data: Partial<T>): Promise<T> {
    try {
      const response = await this.api.put<T>(`${this.endpoint}/${id}`, data)
      return response.data
    } catch (error) {
      throw this.handleError(error)
    }
  }

  async delete(id: string): Promise<void> {
    try {
      await this.api.delete(`${this.endpoint}/${id}`)
    } catch (error) {
      throw this.handleError(error)
    }
  }

  protected handleError(error: any): ApiError {
    if (error.status && error.message) {
      return error as ApiError
    }
    return {
      message: 'An unexpected error occurred',
      status: 500,
      details: error,
    }
  }
}
