import { reactive } from 'vue'

const storedToken = localStorage.getItem('gardening_admin_token')
const storedUsername = localStorage.getItem('gardening_admin_username')
const storedRoles = localStorage.getItem('gardening_admin_roles')
const storedPermissions = localStorage.getItem('gardening_admin_permissions')

export const authState = reactive({
  token: storedToken || '',
  username: storedUsername || '',
  roles: storedRoles ? JSON.parse(storedRoles) : [],
  permissions: storedPermissions ? JSON.parse(storedPermissions) : [],
})

export function setAuthSession(payload) {
  authState.token = payload.access_token
  authState.username = payload.username
  authState.roles = payload.roles
  authState.permissions = payload.permissions || []

  localStorage.setItem('gardening_admin_token', payload.access_token)
  localStorage.setItem('gardening_admin_username', payload.username)
  localStorage.setItem('gardening_admin_roles', JSON.stringify(payload.roles))
  localStorage.setItem('gardening_admin_permissions', JSON.stringify(payload.permissions || []))
}

export function clearAuthSession() {
  authState.token = ''
  authState.username = ''
  authState.roles = []
  authState.permissions = []

  localStorage.removeItem('gardening_admin_token')
  localStorage.removeItem('gardening_admin_username')
  localStorage.removeItem('gardening_admin_roles')
  localStorage.removeItem('gardening_admin_permissions')
}

export function hasPermission(permission) {
  return authState.permissions.includes(permission)
}
