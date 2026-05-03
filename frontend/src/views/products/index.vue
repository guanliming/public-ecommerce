<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>商品列表</span>
          <div class="header-actions">
            <el-button type="primary" @click="handleImport">
              <el-icon><Upload /></el-icon>
              批量导入
            </el-button>
            <el-button type="primary" @click="handleCreate">
              <el-icon><Plus /></el-icon>
              发布商品
            </el-button>
          </div>
        </div>
      </template>

      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="关键词">
          <el-input v-model="searchForm.keyword" placeholder="商品标题/描述" clearable />
        </el-form-item>
        <el-form-item label="分类">
          <el-tree-select
            v-model="searchForm.category_id"
            :data="categoryOptions"
            :props="{ value: 'id', label: 'name', children: 'children' }"
            placeholder="请选择分类"
            clearable
            check-strictly
          />
        </el-form-item>
        <el-form-item label="品牌">
          <el-select v-model="searchForm.brand_id" placeholder="请选择品牌" clearable>
            <el-option
              v-for="brand in brandOptions"
              :key="brand.id"
              :label="brand.name"
              :value="brand.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.is_on_sale" placeholder="全部状态" clearable>
            <el-option label="已上架" :value="true" />
            <el-option label="已下架" :value="false" />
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
        <el-table-column prop="main_image" label="主图" width="100">
          <template #default="{ row }">
            <el-image
              v-if="row.main_image"
              :src="row.main_image"
              :preview-src-list="[row.main_image]"
              fit="cover"
              style="width: 60px; height: 60px"
            />
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="商品标题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="brand_name" label="品牌" width="100" />
        <el-table-column prop="category_name" label="分类" width="100" />
        <el-table-column prop="min_price" label="价格区间" width="120">
          <template #default="{ row }">
            <span v-if="row.min_price && row.max_price">
              ¥{{ row.min_price }} - ¥{{ row.max_price }}
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" width="80" />
        <el-table-column prop="sales_count" label="销量" width="80" />
        <el-table-column prop="is_on_sale" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_on_sale ? 'success' : 'danger'">
              {{ row.is_on_sale ? '已上架' : '已下架' }}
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
            <el-button 
              :type="row.is_on_sale ? 'warning' : 'success'" 
              link 
              @click="handleToggleSale(row)"
            >
              {{ row.is_on_sale ? '下架' : '上架' }}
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

    <el-dialog v-model="importDialogVisible" title="批量导入商品" width="600px">
      <el-alert
        title="导入说明"
        type="info"
        :closable="false"
        show-icon
        style="margin-bottom: 20px"
      >
        <template #default>
          <div>
            <p>支持 Excel (.xlsx, .xls) 和 CSV 格式文件</p>
            <p>必需列：title（商品标题）、price（售价）、sku_code（SKU编码）</p>
            <el-button type="primary" link @click="downloadTemplate">下载模板</el-button>
          </div>
        </template>
      </el-alert>
      <el-upload
        ref="uploadRef"
        :auto-upload="false"
        :limit="1"
        :on-change="handleFileChange"
        :on-exceed="handleExceed"
        accept=".xlsx,.xls,.csv"
        drag
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">
          将文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            只能上传 xlsx/xls/csv 文件
          </div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="importDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="importing" @click="submitImport">
          导入
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox, type UploadFile } from 'element-plus'
import {
  Search, Refresh, Plus, Upload, UploadFilled
} from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import {
  getProducts, deleteProduct, toggleSale,
  importProducts, getImportTemplate, type ProductParams
} from '@/api/products'
import { getAllBrands } from '@/api/brands'
import { getBackendCategories } from '@/api/categories'

const router = useRouter()

const loading = ref(false)
const tableData = ref<any[]>([])
const brandOptions = ref<any[]>([])
const categoryOptions = ref<any[]>([])

const searchForm = reactive<ProductParams>({
  keyword: '',
  category_id: undefined,
  brand_id: undefined,
  is_on_sale: undefined
})

const pagination = reactive({
  page: 1,
  page_size: 10,
  total: 0
})

const importDialogVisible = ref(false)
const importing = ref(false)
const uploadFile = ref<File | null>(null)

const formatDate = (date: string) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

const fetchData = async () => {
  loading.value = true
  try {
    const res: any = await getProducts({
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

const fetchBrands = async () => {
  try {
    brandOptions.value = await getAllBrands()
  } catch (e) {
    console.error(e)
  }
}

const fetchCategories = async () => {
  try {
    categoryOptions.value = await getBackendCategories(true, true)
  } catch (e) {
    console.error(e)
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.keyword = ''
  searchForm.category_id = undefined
  searchForm.brand_id = undefined
  searchForm.is_on_sale = undefined
  pagination.page = 1
  fetchData()
}

const handleCreate = () => {
  router.push('/products/create')
}

const handleEdit = (row: any) => {
  router.push(`/products/edit/${row.id}`)
}

const handleToggleSale = async (row: any) => {
  try {
    await toggleSale(row.id)
    ElMessage.success('状态更新成功')
    fetchData()
  } catch (e) {
    console.error(e)
  }
}

const handleDelete = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要删除该商品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteProduct(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (e: any) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '删除失败')
    }
  }
}

const handleImport = () => {
  importDialogVisible.value = true
}

const handleFileChange = (file: UploadFile) => {
  uploadFile.value = file.raw as File
}

const handleExceed = () => {
  ElMessage.warning('只能上传一个文件')
}

const submitImport = async () => {
  if (!uploadFile.value) {
    ElMessage.warning('请选择要导入的文件')
    return
  }
  
  importing.value = true
  try {
    const res: any = await importProducts(uploadFile.value)
    ElMessage.success(`导入完成：成功 ${res.success_count} 条${
      res.failed_count > 0 ? `，失败 ${res.failed_count} 条` : ''
    }`)
    importDialogVisible.value = false
    fetchData()
  } finally {
    importing.value = false
  }
}

const downloadTemplate = async () => {
  try {
    const res: any = await getImportTemplate()
    console.log('模板字段:', res.template_columns)
    ElMessage.info('请参考接口返回的模板字段创建导入文件')
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  fetchData()
  fetchBrands()
  fetchCategories()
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

.header-actions {
  display: flex;
  gap: 10px;
}

.search-form {
  margin-bottom: 20px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
