import { createRouter, createWebHistory } from 'vue-router'

import AccountSettingsView from '../views/AccountSettingsView.vue'
import AdsView from '../views/AdsView.vue'
import AfterSalesView from '../views/AfterSalesView.vue'
import AnalyticsView from '../views/AnalyticsView.vue'
import ChatManagementView from '../views/ChatManagementView.vue'
import CouponsView from '../views/CouponsView.vue'
import DashboardView from '../views/DashboardView.vue'
import LoginView from '../views/LoginView.vue'
import LogisticsSettingsView from '../views/LogisticsSettingsView.vue'
import MarketingCenterView from '../views/MarketingCenterView.vue'
import OrderCreateView from '../views/OrderCreateView.vue'
import OrderDetailView from '../views/OrderDetailView.vue'
import OrdersView from '../views/OrdersView.vue'
import PermissionsView from '../views/PermissionsView.vue'
import ProductCreateView from '../views/ProductCreateView.vue'
import ProductDetailView from '../views/ProductDetailView.vue'
import ProductEditView from '../views/ProductEditView.vue'
import ProductListView from '../views/ProductListView.vue'
import ProductSettingsView from '../views/ProductSettingsView.vue'
import ReturnsView from '../views/ReturnsView.vue'
import ReviewsView from '../views/ReviewsView.vue'
import StaffManagementView from '../views/StaffManagementView.vue'
import StoreDecorationView from '../views/StoreDecorationView.vue'
import StoreSettingsView from '../views/StoreSettingsView.vue'
import SmartPricingView from '../views/SmartPricingView.vue'
import { authState } from '../stores/auth'

const routes = [
  { path: '/login', name: 'login', component: LoginView, meta: { guestOnly: true } },
  { path: '/', name: 'dashboard', component: DashboardView, meta: { requiresAuth: true } },
  { path: '/orders', name: 'orders', component: OrdersView, meta: { requiresAuth: true } },
  { path: '/orders/create', name: 'order-create', component: OrderCreateView, meta: { requiresAuth: true } },
  { path: '/orders/:id', name: 'order-detail', component: OrderDetailView, meta: { requiresAuth: true } },
  { path: '/returns', name: 'returns', component: ReturnsView, meta: { requiresAuth: true } },
  { path: '/logistics', name: 'logistics', component: LogisticsSettingsView, meta: { requiresAuth: true } },
  { path: '/products', name: 'products', component: ProductListView, meta: { requiresAuth: true } },
  { path: '/products/create', name: 'product-create', component: ProductCreateView, meta: { requiresAuth: true } },
  { path: '/products/:id', name: 'product-detail', component: ProductDetailView, meta: { requiresAuth: true } },
  { path: '/products/:id/edit', name: 'product-edit', component: ProductEditView, meta: { requiresAuth: true } },
  { path: '/product-settings', name: 'product-settings', component: ProductSettingsView, meta: { requiresAuth: true } },
  { path: '/marketing', name: 'marketing', component: MarketingCenterView, meta: { requiresAuth: true } },
  { path: '/ads', name: 'ads', component: AdsView, meta: { requiresAuth: true } },
  { path: '/coupons', name: 'coupons', component: CouponsView, meta: { requiresAuth: true } },
  { path: '/chat', name: 'chat', component: ChatManagementView, meta: { requiresAuth: true } },
  { path: '/after-sales', name: 'after-sales', component: AfterSalesView, meta: { requiresAuth: true } },
  { path: '/reviews', name: 'reviews', component: ReviewsView, meta: { requiresAuth: true } },
  { path: '/analytics', name: 'analytics', component: AnalyticsView, meta: { requiresAuth: true } },
  { path: '/store-settings', name: 'store-settings', component: StoreSettingsView, meta: { requiresAuth: true } },
  { path: '/store-decoration', name: 'store-decoration', component: StoreDecorationView, meta: { requiresAuth: true } },
  { path: '/staff', name: 'staff', component: StaffManagementView, meta: { requiresAuth: true } },
  { path: '/account-settings', name: 'account-settings', component: AccountSettingsView, meta: { requiresAuth: true } },
  { path: '/permissions', name: 'permissions', component: PermissionsView, meta: { requiresAuth: true } },
  { path: '/smart-pricing', name: 'smart-pricing', component: SmartPricingView, meta: { requiresAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !authState.token) {
    return { name: 'login' }
  }
  if (to.meta.guestOnly && authState.token) {
    return { name: 'dashboard' }
  }
  return true
})

export default router
