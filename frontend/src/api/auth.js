import { http } from './http'

export async function login(payload) {
  return http.post('/api/v1/auth/login', payload)
}
