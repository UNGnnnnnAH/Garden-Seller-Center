import { http } from './http'

export async function fetchWorkspaceOverview() {
  return http.get('/api/v1/merchant/workspace-overview')
}

export async function fetchReturnOrders() {
  return http.get('/api/v1/merchant/returns')
}

export async function fetchLogisticsSettings() {
  return http.get('/api/v1/merchant/logistics-settings')
}

export async function updateLogisticsSettings(payload) {
  return http.put('/api/v1/merchant/logistics-settings', payload)
}

export async function fetchProductSettings() {
  return http.get('/api/v1/merchant/product-settings')
}

export async function updateProductSettings(payload) {
  return http.put('/api/v1/merchant/product-settings', payload)
}

export async function fetchMarketingOverview() {
  return http.get('/api/v1/merchant/marketing-overview')
}

export async function fetchCampaigns() {
  return http.get('/api/v1/merchant/campaigns')
}

export async function createCampaign(payload) {
  return http.post('/api/v1/merchant/campaigns', payload)
}

export async function updateCampaign(campaignId, payload) {
  return http.patch(`/api/v1/merchant/campaigns/${campaignId}`, payload)
}

export async function fetchChatThreads() {
  return http.get('/api/v1/merchant/chat-threads')
}

export async function replyChatThread(threadId, content) {
  return http.post(`/api/v1/merchant/chat-threads/${threadId}/reply`, { content })
}

export async function fetchReviews() {
  return http.get('/api/v1/merchant/reviews')
}

export async function updateReview(reviewId, payload) {
  return http.patch(`/api/v1/merchant/reviews/${reviewId}`, payload)
}

export async function fetchStoreSettings() {
  return http.get('/api/v1/merchant/store-settings')
}

export async function updateStoreSettings(payload) {
  return http.put('/api/v1/merchant/store-settings', payload)
}

export async function fetchStoreDecoration() {
  return http.get('/api/v1/merchant/store-decoration')
}

export async function updateStoreDecoration(payload) {
  return http.put('/api/v1/merchant/store-decoration', payload)
}

export async function fetchStaffMembers() {
  return http.get('/api/v1/merchant/staff-members')
}

export async function createStaffMember(payload) {
  return http.post('/api/v1/merchant/staff-members', payload)
}

export async function updateStaffMember(staffId, payload) {
  return http.patch(`/api/v1/merchant/staff-members/${staffId}`, payload)
}

export async function fetchAccountSettings() {
  return http.get('/api/v1/merchant/account-settings')
}

export async function updateAccountSettings(payload) {
  return http.put('/api/v1/merchant/account-settings', payload)
}

export async function fetchBusinessAnalytics() {
  return http.get('/api/v1/merchant/business-analytics')
}
