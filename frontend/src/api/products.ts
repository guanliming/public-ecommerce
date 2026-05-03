import request from '@/utils/request'

export interface ProductParams {
  page?: number
  page_size?: number
  keyword?: string
  category_id?: number
  brand_id?: number
  is_on_sale?: boolean
}

export interface ProductData {
  title: string
  description?: string
  main_image?: string
  brand_id?: number
  backend_category_id?: number
  is_on_sale?: boolean
  is_new?: boolean
  is_hot?: boolean
  sort_order?: number
  images?: Array<{ image_url: string; sort_order?: number }>
  skus?: Array<{
    sku_code: string
    barcode?: string
    price: number
    original_price?: number
    cost_price?: number
    stock?: number
    specs?: string
    image_url?: string
  }>
}

export function getProducts(params: ProductParams) {
  return request({
    url: '/products',
    method: 'get',
    params
  })
}

export function getAllProducts(params?: Partial<ProductParams>) {
  return request({
    url: '/products/all',
    method: 'get',
    params
  })
}

export function getProduct(id: number) {
  return request({
    url: `/products/${id}`,
    method: 'get'
  })
}

export function createProduct(data: ProductData) {
  return request({
    url: '/products',
    method: 'post',
    data
  })
}

export function updateProduct(id: number, data: Partial<ProductData>) {
  return request({
    url: `/products/${id}`,
    method: 'put',
    data
  })
}

export function deleteProduct(id: number) {
  return request({
    url: `/products/${id}`,
    method: 'delete'
  })
}

export function toggleSale(id: number) {
  return request({
    url: `/products/${id}/toggle-sale`,
    method: 'put'
  })
}

export function importProducts(file: File) {
  const formData = new FormData()
  formData.append('file', file)
  return request({
    url: '/import/products',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export function getImportTemplate() {
  return request({
    url: '/import/template/products',
    method: 'get'
  })
}
