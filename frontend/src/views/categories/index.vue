<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>分类管理</span>
          <el-radio-group v-model="activeType" size="small" style="margin-right: auto; margin-left: 20px">
            <el-radio-button label="backend">后台分类</el-radio-button>
            <el-radio-button label="frontend">前台分类</el-radio-button>
          </el-radio-group>
          <el-button type="primary" @click="handleCreate">
            <el-icon><Plus /></el-icon>
            添加分类
          </el-button>
        </div>
      </template>

      <el-table
        :data="tableData"
        v-loading="loading"
        stripe
        row-key="id"
        :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
        default-expand-all
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="分类名称" min-width="200" />
        <el-table-column prop="level" label="层级" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ row.level }}级分类</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sort_order" label="排序" width="100" />
        <el-table-column v-if="activeType === 'frontend'" prop="is_show" label="显示" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_show ? 'success' : 'info'" size="small">
              {{ row.is_show ? '显示' : '隐藏' }}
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
            <el-button type="success" link @click="handleAddChild(row)">
              添加子分类
            </el-button>
            <el-button type="danger" link @click="handleDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="上级分类">
          <el-tree-select
            v-model="form.parent_id"
            :data="categoryOptions"
            :props="{ value: 'id', label: 'name', children: 'children', disabled: 'disabled' }"
            placeholder="请选择上级分类（不选则为一级分类）"
            clearable
            check-strictly
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="分类名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item v-if="activeType === 'frontend'" label="图标URL">
          <el-input v-model="form.icon" placeholder="请输入图标图片URL" />
        </el-form-item>
        <el-form-item v-if="activeType === 'frontend'" label="横幅URL">
          <el-input v-model="form.banner" placeholder="请输入横幅图片URL" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort_order" :min="0" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
        <el-form-item v-if="activeType === 'frontend'" label="前台显示">
          <el-switch v-model="form.is_show" active-text="显示" inactive-text="隐藏" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import {
  getBackendCategories, createBackendCategory, updateBackendCategory, deleteBackendCategory,
  getFrontendCategories, createFrontendCategory, updateFrontendCategory, deleteFrontendCategory,
  type CategoryData
} from '@/api/categories'

const loading = ref(false)
const tableData = ref<any[]>([])
const categoryOptions = ref<any[]>([])
const dialogVisible = ref(false)
const submitting = ref(false)
const editId = ref<number | null>(null)
const activeType = ref<'backend' | 'frontend'>('backend')
const formRef = ref<FormInstance>()

const form = reactive<CategoryData & { parent_id?: number }>({
  name: '',
  parent_id: undefined,
  level: 1,
  sort_order: 0,
  is_active: true,
  icon: '',
  banner: '',
  is_show: true
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入分类名称', trigger: 'blur' }]
}

const dialogTitle = computed(() => {
  if (editId.value) return '编辑分类'
  if (form.parent_id) return '添加子分类'
  return '添加分类'
})

const formatDate = (date: string) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

const fetchData = async () => {
  loading.value = true
  try {
    let data
    if (activeType.value === 'backend') {
      data = await getBackendCategories(true)
    } else {
      data = await getFrontendCategories(true)
    }
    tableData.value = data as any[]
  } finally {
    loading.value = false
  }
}

const fetchOptions = async () => {
  try {
    let data
    if (activeType.value === 'backend') {
      data = await getBackendCategories(true, true)
    } else {
      data = await getFrontendCategories(true, true)
    }
    
    const addDisabled = (items: any[], excludeId?: number): any[] => {
      return items.map(item => ({
        ...item,
        disabled: item.id === excludeId,
        children: item.children ? addDisabled(item.children, excludeId) : undefined
      }))
    }
    
    categoryOptions.value = addDisabled(data as any[], editId.value || undefined)
  } catch (e) {
    console.error(e)
  }
}

const resetForm = () => {
  form.name = ''
  form.parent_id = undefined
  form.level = 1
  form.sort_order = 0
  form.is_active = true
  form.icon = ''
  form.banner = ''
  form.is_show = true
}

const handleCreate = () => {
  editId.value = null
  resetForm()
  fetchOptions()
  dialogVisible.value = true
}

const handleAddChild = (row: any) => {
  editId.value = null
  resetForm()
  form.parent_id = row.id
  form.level = row.level + 1
  fetchOptions()
  dialogVisible.value = true
}

const handleEdit = (row: any) => {
  editId.value = row.id
  form.name = row.name
  form.parent_id = row.parent_id
  form.level = row.level
  form.sort_order = row.sort_order
  form.is_active = row.is_active
  if (activeType.value === 'frontend') {
    form.icon = row.icon || ''
    form.banner = row.banner || ''
    form.is_show = row.is_show
  }
  fetchOptions()
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        const data = { ...form }
        
        if (editId.value) {
          if (activeType.value === 'backend') {
            await updateBackendCategory(editId.value, data)
          } else {
            await updateFrontendCategory(editId.value, data)
          }
          ElMessage.success('更新成功')
        } else {
          if (activeType.value === 'backend') {
            await createBackendCategory(data)
          } else {
            await createFrontendCategory(data)
          }
          ElMessage.success('创建成功')
        }
        dialogVisible.value = false
        fetchData()
      } finally {
        submitting.value = false
      }
    }
  })
}

const handleDelete = async (row: any) => {
  try {
    await ElMessageBox.confirm('确定要删除该分类吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    if (activeType.value === 'backend') {
      await deleteBackendCategory(row.id)
    } else {
      await deleteFrontendCategory(row.id)
    }
    ElMessage.success('删除成功')
    fetchData()
  } catch (e: any) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '删除失败')
    }
  }
}

watch(activeType, () => {
  resetForm()
  fetchData()
})

onMounted(() => {
  fetchData()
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
</style>
