import request from '@/utils/request'

export interface SKUParams {
  page?: number
  page_size?: number
  product_id?: number
  sku_code?: string
  barcode?: string
  is_active?: boolean
}

export interface SKUData {
  sku_code: string
  barcode?: string
  price: number
  original_price?: number
  cost_price?: number
  stock?: number
  weight?: number
  specs?: string
  image_url?: string
  is_active?: boolean
}

export function getSKUs(params: SKUParams) {
  return request({
    url: '/skus',
    method: 'get',
    params
  })
}

export function getProductSKUs(productId: number) {
  return request({
    url: `/skus/product/${productId}`,
    method: 'get'
  })
}

export function getSKU(id: number) {
  return request({
    url: `/skus/${id}`,
    method: 'get'
  })
}

export function createSKU(productId: number, data: SKUData) {
  return request({
    url: '/skus',
    method: 'post',
    params: { product_id: productId },
    data
  })
}

export function updateSKU(id: number, data: Partial<SKUData>) {
  return request({
    url: `/skus/${id}`,
    method: 'put',
    data
  })
}

export function deleteSKU(id: number) {
  return request({
    url: `/skus/${id}`,
    method: 'delete'
  })
}

export function updateStock(id: number, quantity: number) {
  return request({
    url: `/skus/${id}/stock`,
    method: 'put',
    params: { quantity }
  })
}
