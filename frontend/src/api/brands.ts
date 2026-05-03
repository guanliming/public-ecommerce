import request from '@/utils/request'

export interface BrandParams {
  page?: number
  page_size?: number
  keyword?: string
  is_active?: boolean
}

export interface BrandData {
  name: string
  logo?: string
  description?: string
  sort_order?: number
  is_active?: boolean
}

export function getBrands(params: BrandParams) {
  return request({
    url: '/brands',
    method: 'get',
    params
  })
}

export function getAllBrands() {
  return request({
    url: '/brands/all',
    method: 'get'
  })
}

export function getBrand(id: number) {
  return request({
    url: `/brands/${id}`,
    method: 'get'
  })
}

export function createBrand(data: BrandData) {
  return request({
    url: '/brands',
    method: 'post',
    data
  })
}

export function updateBrand(id: number, data: Partial<BrandData>) {
  return request({
    url: `/brands/${id}`,
    method: 'put',
    data
  })
}

export function deleteBrand(id: number) {
  return request({
    url: `/brands/${id}`,
    method: 'delete'
  })
}
