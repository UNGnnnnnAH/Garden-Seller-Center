import { http } from './http'

export async function fetchRoles() {
  return http.get('/api/v1/rbac/roles')
}

export async function assignUserRoles(userId, roles) {
  return http.put(`/api/v1/rbac/users/${userId}/roles`, { roles })
}

export async function fetchPermissionGroups() {
  return http.get('/api/v1/rbac/permissions/groups')
}

export async function updateRolePermissions(roleCode, permissions) {
  return http.put(`/api/v1/rbac/roles/${roleCode}/permissions`, { permissions })
}
