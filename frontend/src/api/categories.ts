import request from '@/utils/request'

export interface CategoryData {
  name: string
  parent_id?: number
  level?: number
  sort_order?: number
  is_active?: boolean
  icon?: string
  banner?: string
  is_show?: boolean
}

export function getBackendCategories(asTree = true, isActive?: boolean) {
  return request({
    url: '/categories/backend',
    method: 'get',
    params: { as_tree: asTree, is_active: isActive }
  })
}

export function getBackendCategory(id: number) {
  return request({
    url: `/categories/backend/${id}`,
    method: 'get'
  })
}

export function createBackendCategory(data: CategoryData) {
  return request({
    url: '/categories/backend',
    method: 'post',
    data
  })
}

export function updateBackendCategory(id: number, data: Partial<CategoryData>) {
  return request({
    url: `/categories/backend/${id}`,
    method: 'put',
    data
  })
}

export function deleteBackendCategory(id: number) {
  return request({
    url: `/categories/backend/${id}`,
    method: 'delete'
  })
}

export function getFrontendCategories(asTree = true, isActive?: boolean) {
  return request({
    url: '/categories/frontend',
    method: 'get',
    params: { as_tree: asTree, is_active: isActive }
  })
}

export function getFrontendCategory(id: number) {
  return request({
    url: `/categories/frontend/${id}`,
    method: 'get'
  })
}

export function createFrontendCategory(data: CategoryData) {
  return request({
    url: '/categories/frontend',
    method: 'post',
    data
  })
}

export function updateFrontendCategory(id: number, data: Partial<CategoryData>) {
  return request({
    url: `/categories/frontend/${id}`,
    method: 'put',
    data
  })
}

export function deleteFrontendCategory(id: number) {
  return request({
    url: `/categories/frontend/${id}`,
    method: 'delete'
  })
}
