import { http } from './http'

export async function fetchUsers(page = 1, pageSize = 20) {
  return http.get(`/api/v1/users?page=${page}&page_size=${pageSize}`)
}

export async function searchUsers({ page = 1, pageSize = 20, keyword = '', status = '' } = {}) {
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) })
  if (keyword) params.set('keyword', keyword)
  if (status) params.set('status', status)
  return http.get(`/api/v1/users?${params.toString()}`)
}

export async function createUser(payload) {
  return http.post('/api/v1/users', payload)
}

export async function updateUser(userId, payload) {
  return http.patch(`/api/v1/users/${userId}`, payload)
}
