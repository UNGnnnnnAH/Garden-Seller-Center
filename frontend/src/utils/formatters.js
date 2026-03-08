export const productKindMap = {
  STANDARD: '普通商品',
  BUNDLE: '组合商品',
}

export const productCategoryMap = {
  MECHANICAL_TOOL: '机械工具',
  HAND_TOOL: '手动工具',
  SEED: '种子',
  LIVE_PLANT: '活体植物',
  SOIL_FERTILIZER: '营养土/肥料',
  POT_ACCESSORY: '花盆/配件',
  BUNDLE: '组合套装',
}

export const productStatusMap = {
  DRAFT: '草稿',
  ACTIVE: '上架中',
  INACTIVE: '已下架',
}

export const orderStatusMap = {
  PENDING_PAYMENT: '待付款',
  PROCESSING: '待出货',
  SHIPPED: '运输中',
  DELIVERED: '已完成',
  CANCELLED: '已取消',
  REFUNDING: '退货/退款中',
}

export const campaignStatusMap = {
  ACTIVE: '进行中',
  PLANNED: '待开始',
  PAUSED: '已暂停',
  COMPLETED: '已结束',
}

export const reviewStatusMap = {
  PENDING_REPLY: '待回复',
  REPLIED: '已回复',
  ARCHIVED: '已归档',
}

export const roleLabelMap = {
  admin: '超级管理员',
  catalog_manager: '商品管理员',
  pricing_manager: '定价管理员',
  customer_service: '客服专员',
  agent: 'AI 助理',
  ops: '运营人员',
}

export function formatProductKind(value) {
  return productKindMap[value] || value
}

export function formatProductCategory(value) {
  return productCategoryMap[value] || value
}

export function formatProductStatus(value) {
  return productStatusMap[value] || value
}

export function formatOrderStatus(value) {
  return orderStatusMap[value] || value
}

export function formatCampaignStatus(value) {
  return campaignStatusMap[value] || value
}

export function formatReviewStatus(value) {
  return reviewStatusMap[value] || value
}

export function formatRole(value) {
  return roleLabelMap[value] || value
}

export function formatCurrency(value) {
  return `¥${Number(value || 0).toFixed(2)}`
}

export function formatDateTime(value) {
  if (!value) return '暂无'
  return new Date(value).toLocaleString('zh-CN')
}
