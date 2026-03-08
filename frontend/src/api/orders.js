import { http } from './http'

export async function fetchOrders(page = 1, pageSize = 20) {
  return http.get(`/api/v1/orders?page=${page}&page_size=${pageSize}`)
}

export async function searchOrders({ page = 1, pageSize = 20, keyword = '', status = '' } = {}) {
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) })
  if (keyword) params.set('keyword', keyword)
  if (status) params.set('status', status)
  return http.get(`/api/v1/orders?${params.toString()}`)
}

export async function fetchOrderDetail(orderId) {
  return http.get(`/api/v1/orders/${orderId}`)
}

export async function updateOrderStatus(orderId, payload) {
  return http.put(`/api/v1/orders/${orderId}/status`, {
    target_status: payload.target_status,
    note: payload.note,
    carrier: payload.carrier,
    tracking_no: payload.tracking_no,
  })
}

export async function createOrder(payload) {
  return http.post('/api/v1/orders', payload)
}

export async function bulkShipOrders(payload) {
  return http.post('/api/v1/orders/bulk-ship', payload)
}
