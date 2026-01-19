// Base types
export interface BaseEntity {
  ID: string
  created_at?: string
  updated_at?: string
}

// User types
export interface User extends BaseEntity {
  name: string
  password?: string // Only for creation/updates
  project_id?: string | null // null for zero-users, project ID for project users
  project_title?: string | null // Project title for readability
  is_zero_user?: boolean
  active?: boolean // User active status
  data?: Record<string, any> | null // User metadata
}

// Token types
export interface UserToken {
  ID: string
  token: string
  project_id: string
  project_title?: string | null
  expires_at?: string | null
  created_at?: string | null
}

// Project types
export interface Project extends BaseEntity {
  title: string
  secret: string // Project key - used for login and management
  description?: string
  owner_id?: string | null // Owner user ID (null means created by system)
  owner_name?: string | null // Owner user name for readability
  active?: boolean // Project active status
  data?: Record<string, any> | null // Metadata: OAuth credentials, External auth config, etc.
  users_count?: number
  groups_count?: number
  permissions_count?: number
  user_permissions_count?: number
}

// Authorization Request types
export interface AuthorizationRequest extends BaseEntity {
  verification_id: string
  username: string
  project_id: string
  project_title?: string | null // Project title for readability
  provider_type: string // password, oauth, external
  provider_name?: string | null // For OAuth: "google", "github", etc.
  status: string // success, failed, pending, expired
  status2fa: string // disabled, passed, failed, processing
  data?: string | null // Metadata as string (for External provider)
  user_id?: string | null
  user_name?: string | null // User name for readability
  ip_address?: string | null // For quota tracking
  expires_at: string
}

// Permission types
export interface Permission extends BaseEntity {
  entity_id: string
  entity_title?: string | null // External object title for readability
  item_id?: string | null
  permissions: string // PermissionsType: read, write, delete, admin
  user_id?: string | null
  user_name?: string | null // User name for readability
  group_id?: string | null
  group_name?: string | null // Group name for readability
  project_id?: string | null // Project ID for master admin view
  project_title?: string | null // Project title for readability
}

// Group types
export interface UserGroup extends BaseEntity {
  name: string
  description?: string
  project_id: string
  project_title?: string | null // Project title for readability
  active?: boolean // Group active status
  users_count?: number // Number of users in group
  permissions_count?: number // Number of permissions for group
}

// External Object types
export interface ExternalObject extends BaseEntity {
  title: string
  data?: Record<string, any>
  project_id: string
  project_title?: string | null
  permissions_count?: number
  user_permissions_count?: number
}

// Relationship types
export interface UserToProject {
  ID: string
  user_id: string
  project_id: string
  created_at?: string
}

export interface UserToUserGroup {
  ID: string
  user_id: string
  group_id: string
  created_at?: string
}

export interface UserPermissions {
  ID: string
  user_id: string
  project_id: string
  entity_id: string
  item_id?: string | null
  permissions: string // PermissionsType: read, write, delete, admin
  created_at?: string
  updated_at?: string
}

export interface GroupPermissions {
  ID: string
  group_id: string
  permission_id: string
  entity_id?: string
  item_id?: string
  created_at?: string
}

// API Request/Response types
export interface LoginRequest {
  username: string
  password: string
  project_secret: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  expires_in: number
  user: User
}

export interface PermissionCheckRequest {
  entity_id: string
  item_id?: string
  required_permission: string
}

export interface PermissionCheckResponse {
  has_permission: boolean
  user_permissions: string[]
  group_permissions: string[]
}

// List response types
export interface UserWithProjects extends User {
  projects?: Project[]
  permissions?: Permission[]
  groups?: UserGroup[]
}

export interface ProjectWithDetails extends Project {
  users_count?: number
  groups_count?: number
  permissions_count?: number
  user_permissions_count?: number
}

export interface GroupWithDetails extends UserGroup {
  users_count?: number
  permissions_count?: number
  users?: User[]
  permissions?: Permission[]
}
