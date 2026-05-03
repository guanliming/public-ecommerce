<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>SKU列表</span>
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
        <el-form-item label="SKU编码">
          <el-input v-model="searchForm.sku_code" placeholder="请输入SKU编码" clearable />
        </el-form-item>
        <el-form-item label="条形码">
          <el-input v-model="searchForm.barcode" placeholder="请输入条形码" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.is_active" placeholder="全部状态" clearable>
            <el-option label="启用" :value="true" />
            <el-option label="禁用" :value="false" />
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
        <el-table-column prop="sku_code" label="SKU编码" width="150" />
        <el-table-column prop="barcode" label="条形码" width="150" />
        <el-table-column prop="specs" label="规格" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.specs">{{ row.specs }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="price" label="售价" width="120">
          <template #default="{ row }">
            <span class="price">¥{{ row.price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="original_price" label="原价" width="120">
          <template #default="{ row }">
            <span v-if="row.original_price" class="original-price">¥{{ row.original_price }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" width="100">
          <template #default="{ row }">
            <el-tag :type="row.stock > 0 ? 'success' : 'danger'" size="small">
              {{ row.stock }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">
              编辑
            </el-button>
            <el-button type="success" link @click="handleAdjustStock(row)">
              调整库存
            </el-button>
            <el-button type="danger" link @click="handleDelete(row)">
              删除
            </el-button>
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

    <el-dialog v-model="editDialogVisible" :title="editDialogTitle" width="600px">
      <el-form
        ref="editFormRef"
        :model="editForm"
        :rules="editRules"
        label-width="100px"
      >
        <el-form-item label="SKU编码" prop="sku_code">
          <el-input v-model="editForm.sku_code" placeholder="请输入SKU编码" />
        </el-form-item>
        <el-form-item label="条形码">
          <el-input v-model="editForm.barcode" placeholder="请输入条形码" />
        </el-form-item>
        <el-form-item label="规格">
          <el-input v-model="editForm.specs" placeholder="如：黑色+128G" />
        </el-form-item>
        <el-form-item label="售价" prop="price">
          <el-input-number
            v-model="editForm.price"
            :min="0"
            :precision="2"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="原价">
          <el-input-number
            v-model="editForm.original_price"
            :min="0"
            :precision="2"
            :controls="false"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="成本价">
          <el-input-number
            v-model="editForm.cost_price"
            :min="0"
            :precision="2"
            :controls="false"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="库存" prop="stock">
          <el-input-number
            v-model="editForm.stock"
            :min="0"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="editForm.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleEditSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="stockDialogVisible" title="调整库存" width="400px">
      <el-form label-width="80px">
        <el-form-item label="当前库存">
          <el-input :value="currentStock" disabled />
        </el-form-item>
        <el-form-item label="调整数量">
          <el-input-number
            v-model="adjustQuantity"
            :min="-currentStock"
            placeholder="正数增加，负数减少"
            style="width: 100%"
          />
          <span class="adjust-hint">调整后库存：{{ currentStock + adjustQuantity }}</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="stockDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="adjustingStock" @click="handleStockSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import {
  getSKUs, updateSKU, deleteSKU, updateStock,
  type SKUParams, type SKUData
} from '@/api/skus'
import { getProducts } from '@/api/products'

const loading = ref(false)
const tableData = ref<any[]>([])
const productOptions = ref<any[]>([])
const editDialogVisible = ref(false)
const stockDialogVisible = ref(false)
const submitting = ref(false)
const adjustingStock = ref(false)
const editId = ref<number | null>(null)
const editFormRef = ref<FormInstance>()

const searchForm = reactive<SKUParams>({
  product_id: undefined,
  sku_code: '',
  barcode: '',
  is_active: undefined
})

const pagination = reactive({
  page: 1,
  page_size: 10,
  total: 0
})

const editForm = reactive<SKUData>({
  sku_code: '',
  barcode: '',
  specs: '',
  price: 0,
  original_price: undefined,
  cost_price: undefined,
  stock: 0,
  is_active: true
})

const editRules: FormRules = {
  sku_code: [{ required: true, message: '请输入SKU编码', trigger: 'blur' }],
  price: [{ required: true, message: '请输入售价', trigger: 'blur' }],
  stock: [{ required: true, message: '请输入库存', trigger: 'blur' }]
}

const currentStock = ref(0)
const adjustQuantity = ref(0)

const editDialogTitle = computed(() => editId.value ? '编辑SKU' : '添加SKU')

const formatDate = (date: string) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await getSKUs({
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
  searchForm.sku_code = ''
  searchForm.barcode = ''
  searchForm.is_active = undefined
  pagination.page = 1
  fetchData()
}

const handleEdit = (row: any) => {
  editId.value = row.id
  editForm.sku_code = row.sku_code
  editForm.barcode = row.barcode || ''
  editForm.specs = row.specs || ''
  editForm.price = row.price
  editForm.original_price = row.original_price
  editForm.cost_price = row.cost_price
  editForm.stock = row.stock
  editForm.is_active = row.is_active
  editDialogVisible.value = true
}

const handleEditSubmit = async () => {
  if (!editFormRef.value || !editId.value) return
  
  await editFormRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        await updateSKU(editId.value, editForm)
        ElMessage.success('更新成功')
        editDialogVisible.value = false
        fetchData()
      } finally {
        submitting.value = false
      }
    }
  })
}

const handleAdjustStock = (row: any) => {
  editId.value = row.id
  currentStock.value = row.stock
  adjustQuantity.value = 0
  stockDialogVisible.value = true
}

const handleStockSubmit = async () => {
  if (!editId.value) return
  
  adjustingStock.value = true
  try {
    await updateStock(editId.value, adjustQuantity.value)
    ElMessage.success('库存调整成功')
    stockDialogVisible.value = false
    fetchData()
  } finally {
    adjustingStock.value = false
  }
}

const handleDelete = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要删除该SKU吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteSKU(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (e: any) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '删除失败')
    }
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

.price {
  color: #f56c6c;
  font-weight: bold;
}

.original-price {
  color: #909399;
  text-decoration: line-through;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.adjust-hint {
  display: block;
  margin-top: 8px;
  color: #909399;
  font-size: 12px;
}
</style>
