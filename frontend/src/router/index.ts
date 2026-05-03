import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import Layout from '@/layouts/index.vue'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: Layout,
    redirect: '/products',
    children: [
      {
        path: 'products',
        name: 'Products',
        component: () => import('@/views/products/index.vue'),
        meta: { title: '商品管理', icon: 'Goods' }
      },
      {
        path: 'products/create',
        name: 'ProductCreate',
        component: () => import('@/views/products/form.vue'),
        meta: { title: '发布商品', hidden: true }
      },
      {
        path: 'products/edit/:id',
        name: 'ProductEdit',
        component: () => import('@/views/products/form.vue'),
        meta: { title: '编辑商品', hidden: true }
      },
      {
        path: 'brands',
        name: 'Brands',
        component: () => import('@/views/brands/index.vue'),
        meta: { title: '品牌管理', icon: 'Collection' }
      },
      {
        path: 'categories',
        name: 'Categories',
        component: () => import('@/views/categories/index.vue'),
        meta: { title: '分类管理', icon: 'Menu' }
      },
      {
        path: 'skus',
        name: 'SKUs',
        component: () => import('@/views/skus/index.vue'),
        meta: { title: 'SKU管理', icon: 'PriceTag' }
      },
      {
        path: 'reviews',
        name: 'Reviews',
        component: () => import('@/views/reviews/index.vue'),
        meta: { title: '评价管理', icon: 'ChatDotRound' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
