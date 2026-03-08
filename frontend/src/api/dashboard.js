import { http } from './http'

export async function fetchDashboardOverview() {
  return http.get('/api/v1/dashboard/overview')
}
