import { http } from './http'

export async function fetchCoupons() {
  return http.get('/api/v1/coupons')
}

export async function searchCoupons({ page = 1, pageSize = 20, keyword = '', enabled = '' } = {}) {
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) })
  if (keyword) params.set('keyword', keyword)
  if (enabled !== '') params.set('enabled', String(enabled))
  return http.get(`/api/v1/coupons?${params.toString()}`)
}

export async function createCoupon(payload) {
  return http.post('/api/v1/coupons', payload)
}

export async function updateCoupon(couponId, payload) {
  return http.patch(`/api/v1/coupons/${couponId}`, payload)
}

export async function deleteCoupon(couponId) {
  return http.delete(`/api/v1/coupons/${couponId}`)
}
