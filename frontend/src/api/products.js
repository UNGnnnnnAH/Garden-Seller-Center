import { http } from './http'

export async function fetchProducts(page = 1, pageSize = 20) {
  return http.get(`/api/v1/products?page=${page}&page_size=${pageSize}`)
}

export async function searchProducts({ page = 1, pageSize = 20, keyword = '', status = '' } = {}) {
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) })
  if (keyword) params.set('keyword', keyword)
  if (status) params.set('status', status)
  return http.get(`/api/v1/products?${params.toString()}`)
}

export async function fetchProductDetail(productId) {
  return http.get(`/api/v1/products/${productId}`)
}

export async function createProduct(payload) {
  return http.post('/api/v1/products', payload)
}

export async function updateProduct(productId, payload) {
  return http.patch(`/api/v1/products/${productId}`, payload)
}

export async function publishProduct(productId) {
  return http.post(`/api/v1/products/${productId}/publish`, {})
}

export async function uploadProductImages(files) {
  return http.upload('/api/v1/products/upload-images', files)
}

export async function deleteProductMedia(productId, mediaUrl) {
  return http.delete(`/api/v1/products/${productId}/media`, { media_url: mediaUrl })
}

export async function reorderProductMedia(productId, mediaUrls) {
  return http.put(`/api/v1/products/${productId}/media/reorder`, { media_urls: mediaUrls })
}

export async function smartPricing(payload) {
  return http.post('/api/v1/products/smart-pricing', payload)
}

export async function submitAfterSalesCase(payload) {
  return http.post('/api/v1/products/after-sales/rag-case', payload)
}
