<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>评价列表</span>
        </div>
      </template>

      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="商品">
          <el-select
            v-model="searchForm.product_id"
            placeholder="请选择商品"
            filterable
            clearable
            style="width: 250px"
          >
            <el-option
              v-for="product in productOptions"
              :key="product.id"
              :label="product.title"
              :value="product.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="用户名">
          <el-input v-model="searchForm.user_name" placeholder="请输入用户名" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部状态" clearable>
            <el-option label="待审核" value="pending" />
            <el-option label="已通过" value="approved" />
            <el-option label="已拒绝" value="rejected" />
          </el-select>
        </el-form-item>
        <el-form-item label="评分">
          <el-select v-model="searchForm.rating" placeholder="全部评分" clearable>
            <el-option label="1星" :value="1" />
            <el-option label="2星" :value="2" />
            <el-option label="3星" :value="3" />
            <el-option label="4星" :value="4" />
            <el-option label="5星" :value="5" />
          </el-select>
        </el-form-item>
        <el-form-item label="屏蔽">
          <el-select v-model="searchForm.is_blocked" placeholder="全部" clearable>
            <el-option label="已屏蔽" :value="true" />
            <el-option label="未屏蔽" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="product_title" label="商品" min-width="180" show-overflow-tooltip />
        <el-table-column prop="user_name" label="用户" width="120">
          <template #default="{ row }">
            <div class="user-info">
              <el-avatar v-if="row.user_avatar" :size="24" :src="row.user_avatar" />
              <el-avatar v-else :size="24" icon="UserFilled" />
              <span class="user-name">{{ row.is_anonymous ? '匿名用户' : row.user_name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="rating" label="评分" width="120">
          <template #default="{ row }">
            <el-rate :model-value="row.rating" disabled text-color="#ff9900" />
          </template>
        </el-table-column>
        <el-table-column prop="content" label="评价内容" min-width="200" show-overflow-tooltip />
        <el-table-column prop="sku_specs" label="规格" width="150" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.sku_specs">{{ row.sku_specs }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="审核状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_blocked" label="屏蔽" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_blocked ? 'danger' : 'success'" size="small">
              {{ row.is_blocked ? '已屏蔽' : '正常' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="300" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">
              查看
            </el-button>
            <template v-if="row.status === 'pending'">
              <el-button type="success" link @click="handleApprove(row)">
                通过
              </el-button>
              <el-button type="warning" link @click="handleReject(row)">
                拒绝
              </el-button>
            </template>
            <el-button type="info" link @click="handleReply(row)">
              回复
            </el-button>
            <template v-if="!row.is_blocked">
              <el-button type="danger" link @click="handleBlock(row)">
                屏蔽
              </el-button>
            </template>
            <template v-else>
              <el-button type="success" link @click="handleUnblock(row)">
                取消屏蔽
              </el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.page_size"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <el-dialog v-model="viewDialogVisible" title="评价详情" width="600px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="商品">
          {{ currentReview?.product_title }}
        </el-descriptions-item>
        <el-descriptions-item label="用户">
          {{ currentReview?.is_anonymous ? '匿名用户' : currentReview?.user_name }}
        </el-descriptions-item>
        <el-descriptions-item label="评分">
          <el-rate :model-value="currentReview?.rating ?? 0" disabled text-color="#ff9900" />
        </el-descriptions-item>
        <el-descriptions-item label="规格">
          {{ currentReview?.sku_specs || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="审核状态" :span="2">
          <el-tag :type="getStatusType(currentReview?.status)">
            {{ getStatusText(currentReview?.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="评价内容" :span="2">
          {{ currentReview?.content }}
        </el-descriptions-item>
        <el-descriptions-item label="评价图片" :span="2" v-if="currentReview?.images">
          <div class="review-images">
            <el-image
              v-for="(img, idx) in parseImages(currentReview.images)"
              :key="idx"
              :src="img"
              :preview-src-list="parseImages(currentReview.images)"
              fit="cover"
              style="width: 100px; height: 100px; margin-right: 10px"
            />
          </div>
        </el-descriptions-item>
        <el-descriptions-item label="商家回复" :span="2">
          <div v-if="currentReview?.reply_content">
            <p>{{ currentReview.reply_content }}</p>
            <p class="reply-time">回复时间：{{ formatDate(currentReview.reply_at) }}</p>
          </div>
          <span v-else class="no-reply">暂无回复</span>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <el-dialog v-model="replyDialogVisible" title="回复评价" width="500px">
      <el-form label-width="80px">
        <el-form-item label="评价内容">
          <el-input :value="currentReview?.content" type="textarea" :rows="3" disabled />
        </el-form-item>
        <el-form-item label="回复内容" prop="reply_content">
          <el-input
            v-model="replyContent"
            type="textarea"
            :rows="4"
            placeholder="请输入回复内容"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="replyDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleReplySubmit">
          提交回复
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import {
  getReviews, approveReview, rejectReview, replyReview,
  blockReview, unblockReview, type ReviewParams
} from '@/api/reviews'
import { getProducts } from '@/api/products'

const loading = ref(false)
const tableData = ref<any[]>([])
const productOptions = ref<any[]>([])
const viewDialogVisible = ref(false)
const replyDialogVisible = ref(false)
const submitting = ref(false)
const currentReview = ref<any>(null)
const replyContent = ref('')

const searchForm = reactive<ReviewParams>({
  product_id: undefined,
  user_name: '',
  status: undefined,
  rating: undefined,
  is_blocked: undefined
})

const pagination = reactive({
  page: 1,
  page_size: 10,
  total: 0
})

const formatDate = (date: string) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

const getStatusType = (status?: string) => {
  switch (status) {
    case 'approved': return 'success'
    case 'rejected': return 'danger'
    default: return 'warning'
  }
}

const getStatusText = (status?: string) => {
  switch (status) {
    case 'approved': return '已通过'
    case 'rejected': return '已拒绝'
    default: return '待审核'
  }
}

const parseImages = (images: string) => {
  if (!images) return []
  try {
    return JSON.parse(images)
  } catch {
    return [images]
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await getReviews({
      ...searchForm,
      page: pagination.page,
      page_size: pagination.page_size
    })
    tableData.value = res.items
    pagination.total = res.total
  } finally {
    loading.value = false
  }
}

const fetchProducts = async () => {
  try {
    const res: any = await getProducts({ page: 1, page_size: 1000 })
    productOptions.value = res.items
  } catch (e) {
    console.error(e)
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.product_id = undefined
  searchForm.user_name = ''
  searchForm.status = undefined
  searchForm.rating = undefined
  searchForm.is_blocked = undefined
  pagination.page = 1
  fetchData()
}

const handleView = (row: any) => {
  currentReview.value = { ...row }
  viewDialogVisible.value = true
}

const handleApprove = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要通过该评价吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await approveReview(row.id)
    ElMessage.success('审核通过')
    fetchData()
  } catch (e: any) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '操作失败')
    }
  }
}

const handleReject = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要拒绝该评价吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await rejectReview(row.id)
    ElMessage.success('已拒绝')
    fetchData()
  } catch (e: any) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '操作失败')
    }
  }
}

const handleReply = (row: any) => {
  currentReview.value = { ...row }
  replyContent.value = row.reply_content || ''
  replyDialogVisible.value = true
}

const handleReplySubmit = async () => {
  if (!replyContent.value.trim()) {
    ElMessage.warning('请输入回复内容')
    return
  }
  if (!currentReview.value) return
  
  submitting.value = true
  try {
    await replyReview(currentReview.value.id, replyContent.value)
    ElMessage.success('回复成功')
    replyDialogVisible.value = false
    fetchData()
  } finally {
    submitting.value = false
  }
}

const handleBlock = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要屏蔽该评价吗？屏蔽后将不在前台显示。', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await blockReview(row.id)
    ElMessage.success('已屏蔽')
    fetchData()
  } catch (e: any) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '操作失败')
    }
  }
}

const handleUnblock = async (row: any) => {
  try {
    await unblockReview(row.id)
    ElMessage.success('已取消屏蔽')
    fetchData()
  } catch (e: any) {
    ElMessage.error(e.message || '操作失败')
  }
}

onMounted(() => {
  fetchData()
  fetchProducts()
})
</script>

<style scoped>
.page-container {
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-name {
  color: #606266;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.review-images {
  display: flex;
  flex-wrap: wrap;
}

.reply-time {
  margin-top: 8px;
  color: #909399;
  font-size: 12px;
}

.no-reply {
  color: #909399;
}
</style>
