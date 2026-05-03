<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <el-button @click="handleBack">
            <el-icon><ArrowLeft /></el-icon>
            返回
          </el-button>
          <span>{{ isEdit ? '编辑商品' : '发布商品' }}</span>
          <el-button type="primary" @click="handleSubmit" :loading="submitting">
            保存
          </el-button>
        </div>
      </template>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="120px"
        style="max-width: 800px"
      >
        <el-tabs v-model="activeTab">
          <el-tab-pane label="基本信息" name="basic">
            <el-form-item label="商品标题" prop="title">
              <el-input v-model="form.title" placeholder="请输入商品标题" maxlength="200" />
            </el-form-item>

            <el-form-item label="商品描述">
              <el-input
                v-model="form.description"
                type="textarea"
                :rows="4"
                placeholder="请输入商品描述"
              />
            </el-form-item>

            <el-form-item label="商品主图">
              <el-input v-model="form.main_image" placeholder="请输入图片URL" />
              <div class="image-preview" v-if="form.main_image">
                <el-image :src="form.main_image" fit="cover" style="width: 120px; height: 120px" />
              </div>
            </el-form-item>

            <el-form-item label="品牌" prop="brand_id">
              <el-select v-model="form.brand_id" placeholder="请选择品牌" clearable style="width: 100%">
                <el-option
                  v-for="brand in brandOptions"
                  :key="brand.id"
                  :label="brand.name"
                  :value="brand.id"
                />
              </el-select>
            </el-form-item>

            <el-form-item label="分类" prop="backend_category_id">
              <el-tree-select
                v-model="form.backend_category_id"
                :data="categoryOptions"
                :props="{ value: 'id', label: 'name', children: 'children' }"
                placeholder="请选择分类"
                clearable
                check-strictly
                style="width: 100%"
              />
            </el-form-item>

            <el-form-item label="状态">
              <el-switch v-model="form.is_on_sale" active-text="上架" inactive-text="下架" />
            </el-form-item>

            <el-form-item label="推荐标签">
              <el-checkbox v-model="form.is_new">新品</el-checkbox>
              <el-checkbox v-model="form.is_hot">热销</el-checkbox>
            </el-form-item>

            <el-form-item label="排序">
              <el-input-number v-model="form.sort_order" :min="0" />
            </el-form-item>
          </el-tab-pane>

          <el-tab-pane label="SKU规格" name="sku">
            <el-button type="primary" size="small" @click="addSKU" style="margin-bottom: 15px">
              <el-icon><Plus /></el-icon>
              添加SKU
            </el-button>
            
            <el-table :data="form.skus" border>
              <el-table-column prop="sku_code" label="SKU编码" width="150">
                <template #default="{ row, $index }">
                  <el-input v-model="row.sku_code" size="small" />
                </template>
              </el-table-column>
              <el-table-column prop="barcode" label="条形码" width="150">
                <template #default="{ row }">
                  <el-input v-model="row.barcode" size="small" />
                </template>
              </el-table-column>
              <el-table-column prop="specs" label="规格" width="200">
                <template #default="{ row }">
                  <el-input v-model="row.specs" size="small" placeholder="如: 黑色+128G" />
                </template>
              </el-table-column>
              <el-table-column prop="price" label="售价" width="120">
                <template #default="{ row }">
                  <el-input-number
                    v-model="row.price"
                    :min="0"
                    :precision="2"
                    size="small"
                    style="width: 100%"
                  />
                </template>
              </el-table-column>
              <el-table-column prop="original_price" label="原价" width="120">
                <template #default="{ row }">
                  <el-input-number
                    v-model="row.original_price"
                    :min="0"
                    :precision="2"
                    size="small"
                    style="width: 100%"
                  />
                </template>
              </el-table-column>
              <el-table-column prop="cost_price" label="成本价" width="120">
                <template #default="{ row }">
                  <el-input-number
                    v-model="row.cost_price"
                    :min="0"
                    :precision="2"
                    size="small"
                    style="width: 100%"
                  />
                </template>
              </el-table-column>
              <el-table-column prop="stock" label="库存" width="100">
                <template #default="{ row }">
                  <el-input-number
                    v-model="row.stock"
                    :min="0"
                    size="small"
                    style="width: 100%"
                  />
                </template>
              </el-table-column>
              <el-table-column label="操作" width="80" fixed="right">
                <template #default="{ $index }">
                  <el-button type="danger" link @click="removeSKU($index)">
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>

          <el-tab-pane label="商品图片" name="images">
            <div class="images-list">
              <div
                v-for="(img, index) in form.images"
                :key="index"
                class="image-item"
              >
                <el-image
                  :src="img.image_url"
                  fit="cover"
                  style="width: 100%; height: 100%"
                />
                <div class="image-actions">
                  <el-button type="danger" link @click="removeImage(index)">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </div>
              </div>
              <div class="add-image" @click="showImageDialog">
                <el-icon><Plus /></el-icon>
                <span>添加图片</span>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </el-form>
    </el-card>

    <el-dialog v-model="imageDialogVisible" title="添加图片" width="500px">
      <el-form label-width="80px">
        <el-form-item label="图片URL">
          <el-input v-model="newImageUrl" placeholder="请输入图片URL" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="newImageSort" :min="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="imageDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmAddImage">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { ArrowLeft, Plus, Delete } from '@element-plus/icons-vue'
import { getProduct, createProduct, updateProduct } from '@/api/products'
import { getAllBrands } from '@/api/brands'
import { getBackendCategories } from '@/api/categories'

const router = useRouter()
const route = useRoute()

const formRef = ref<FormInstance>()
const submitting = ref(false)
const activeTab = ref('basic')
const brandOptions = ref<any[]>([])
const categoryOptions = ref<any[]>([])

const imageDialogVisible = ref(false)
const newImageUrl = ref('')
const newImageSort = ref(0)

const isEdit = computed(() => !!route.params.id)

const form = reactive({
  title: '',
  description: '',
  main_image: '',
  brand_id: undefined as number | undefined,
  backend_category_id: undefined as number | undefined,
  is_on_sale: true,
  is_new: false,
  is_hot: false,
  sort_order: 0,
  images: [] as Array<{ image_url: string; sort_order: number }>,
  skus: [] as Array<{
    sku_code: string
    barcode: string
    specs: string
    price: number
    original_price: number | undefined
    cost_price: number | undefined
    stock: number
    image_url: string
    is_active: boolean
  }>
})

const rules: FormRules = {
  title: [{ required: true, message: '请输入商品标题', trigger: 'blur' }]
}

const handleBack = () => {
  router.push('/products')
}

const addSKU = () => {
  form.skus.push({
    sku_code: '',
    barcode: '',
    specs: '',
    price: 0,
    original_price: undefined,
    cost_price: undefined,
    stock: 0,
    image_url: '',
    is_active: true
  })
}

const removeSKU = (index: number) => {
  form.skus.splice(index, 1)
}

const showImageDialog = () => {
  newImageUrl.value = ''
  newImageSort.value = form.images.length
  imageDialogVisible.value = true
}

const confirmAddImage = () => {
  if (!newImageUrl.value) {
    ElMessage.warning('请输入图片URL')
    return
  }
  form.images.push({
    image_url: newImageUrl.value,
    sort_order: newImageSort.value
  })
  imageDialogVisible.value = false
}

const removeImage = (index: number) => {
  form.images.splice(index, 1)
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      if (form.skus.length === 0) {
        ElMessage.warning('请至少添加一个SKU')
        return
      }
      
      const emptySKU = form.skus.find(sku => !sku.sku_code || sku.price <= 0)
      if (emptySKU) {
        ElMessage.warning('请完善SKU信息：SKU编码和售价不能为空')
        return
      }
      
      submitting.value = true
      try {
        const data = {
          ...form,
          skus: form.skus.length > 0 ? form.skus : undefined,
          images: form.images.length > 0 ? form.images : undefined
        }
        
        if (isEdit.value) {
          await updateProduct(Number(route.params.id), data)
          ElMessage.success('更新成功')
        } else {
          await createProduct(data)
          ElMessage.success('创建成功')
        }
        router.push('/products')
      } finally {
        submitting.value = false
      }
    }
  })
}

const fetchProduct = async (id: number) => {
  try {
    const res: any = await getProduct(id)
    form.title = res.title || ''
    form.description = res.description || ''
    form.main_image = res.main_image || ''
    form.brand_id = res.brand_id
    form.backend_category_id = res.backend_category_id
    form.is_on_sale = res.is_on_sale
    form.is_new = res.is_new
    form.is_hot = res.is_hot
    form.sort_order = res.sort_order
    form.images = res.images || []
    form.skus = res.skus || []
  } catch (e) {
    console.error(e)
    ElMessage.error('获取商品信息失败')
    router.push('/products')
  }
}

onMounted(async () => {
  await Promise.all([
    getAllBrands().then(res => { brandOptions.value = res }),
    getBackendCategories(true, true).then(res => { categoryOptions.value = res })
  ])
  
  if (isEdit.value) {
    await fetchProduct(Number(route.params.id))
  } else {
    addSKU()
  }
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

.image-preview {
  margin-top: 10px;
}

.images-list {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
}

.image-item {
  width: 120px;
  height: 120px;
  position: relative;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  overflow: hidden;
}

.image-actions {
  position: absolute;
  top: 0;
  right: 0;
  background: rgba(0, 0, 0, 0.5);
  padding: 2px;
}

.add-image {
  width: 120px;
  height: 120px;
  border: 1px dashed #dcdfe6;
  border-radius: 4px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #909399;
}

.add-image:hover {
  border-color: #409EFF;
  color: #409EFF;
}

.add-image .el-icon {
  font-size: 28px;
  margin-bottom: 5px;
}
</style>
