import request from '@/utils/request'

export interface ReviewParams {
  page?: number
  page_size?: number
  product_id?: number
  user_name?: string
  status?: string
  rating?: number
  is_blocked?: boolean
}

export function getReviews(params: ReviewParams) {
  return request({
    url: '/reviews',
    method: 'get',
    params
  })
}

export function getReview(id: number) {
  return request({
    url: `/reviews/${id}`,
    method: 'get'
  })
}

export function approveReview(id: number) {
  return request({
    url: `/reviews/approve/${id}`,
    method: 'post'
  })
}

export function rejectReview(id: number) {
  return request({
    url: `/reviews/reject/${id}`,
    method: 'post'
  })
}

export function replyReview(id: number, content: string) {
  return request({
    url: `/reviews/reply/${id}`,
    method: 'post',
    params: { reply_content: content }
  })
}

export function blockReview(id: number) {
  return request({
    url: `/reviews/block/${id}`,
    method: 'post'
  })
}

export function unblockReview(id: number) {
  return request({
    url: `/reviews/unblock/${id}`,
    method: 'post'
  })
}

export function deleteReview(id: number) {
  return request({
    url: `/reviews/${id}`,
    method: 'delete'
  })
}
