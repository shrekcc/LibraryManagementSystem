<template>
  <div class="book-edit-container">
    <div class="page-header">
      <el-page-header @back="goBack" content="编辑图书" />
    </div>

    <el-card>
      <el-form
        ref="bookFormRef"
        :model="bookForm"
        :rules="bookRules"
        label-width="120px"
      >
        <el-form-item label="ISBN" prop="isbn">
          <el-input
            v-model="bookForm.isbn"
            placeholder="请输入ISBN"
            maxlength="20"
          />
        </el-form-item>

        <el-form-item label="书名" prop="title">
          <el-input
            v-model="bookForm.title"
            placeholder="请输入书名"
            maxlength="100"
          />
        </el-form-item>

        <el-form-item label="作者" prop="author">
          <el-input
            v-model="bookForm.author"
            placeholder="请输入作者"
            maxlength="50"
          />
        </el-form-item>

        <el-form-item label="出版社" prop="publisher">
          <el-input
            v-model="bookForm.publisher"
            placeholder="请输入出版社"
            maxlength="50"
          />
        </el-form-item>

        <el-form-item label="出版年份" prop="publish_year">
          <el-input-number
            v-model="bookForm.publish_year"
            placeholder="请输入出版年份"
            :min="1900"
            :max="2030"
            controls-position="right"
          />
        </el-form-item>

        <el-form-item label="分类" prop="category_id">
          <el-select v-model="bookForm.category_id" placeholder="请选择分类">
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="总数量" prop="total_copies">
          <el-input-number
            v-model="bookForm.total_copies"
            :min="1"
            :max="1000"
            controls-position="right"
          />
        </el-form-item>

        <el-form-item label="可借数量" prop="available_copies">
          <el-input-number
            v-model="bookForm.available_copies"
            :min="0"
            :max="bookForm.total_copies || 999"
            controls-position="right"
          />
          <div class="form-tip">可借数量不能超过总数量</div>
        </el-form-item>

        <el-form-item label="位置" prop="location">
          <el-input
            v-model="bookForm.location"
            placeholder="请输入存放位置"
            maxlength="50"
          />
        </el-form-item>

        <el-form-item label="简介" prop="description">
          <el-input
            v-model="bookForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入图书简介"
            maxlength="1000"
          />
        </el-form-item>

        <el-form-item label="状态" prop="status">
          <el-select v-model="bookForm.status" placeholder="请选择状态">
            <el-option label="可借" value="available" />
            <el-option label="已借出" value="borrowed" />
            <el-option label="已预约" value="reserved" />
            <el-option label="损坏" value="damaged" />
            <el-option label="丢失" value="lost" />
          </el-select>
        </el-form-item>

        <el-form-item label="封面图片" prop="cover_image">
          <el-upload
            class="upload-demo"
            action="/api/upload"
            :on-preview="handlePreview"
            :on-remove="handleRemove"
            :before-upload="beforeUpload"
            :file-list="fileList"
            list-type="picture"
          >
            <el-button type="primary">点击上传</el-button>
            <template #tip>
              <div class="el-upload__tip">只能上传jpg/png文件，且不超过5MB</div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">
            更新
          </el-button>
          <el-button @click="goBack">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '../utils/request'

const route = useRoute()
const router = useRouter()
const bookFormRef = ref()
const loading = ref(false)
const categories = ref([])
const fileList = ref([])

const bookForm = reactive({
  isbn: '',
  title: '',
  author: '',
  publisher: '',
  publish_year: new Date().getFullYear(),
  category_id: '',
  total_copies: 1,
  available_copies: 1,
  location: '',
  description: '',
  status: 'available',
  cover_image: ''
})

const bookRules = {
  isbn: [
    { required: true, message: '请输入ISBN', trigger: 'blur' },
    { min: 10, max: 20, message: 'ISBN长度在10-20个字符之间', trigger: 'blur' }
  ],
  title: [
    { required: true, message: '请输入书名', trigger: 'blur' },
    { min: 1, max: 100, message: '书名长度在1-100个字符之间', trigger: 'blur' }
  ],
  author: [
    { required: true, message: '请输入作者', trigger: 'blur' },
    { min: 1, max: 50, message: '作者长度在1-50个字符之间', trigger: 'blur' }
  ],
  publisher: [
    { max: 50, message: '出版社长度最多50个字符', trigger: 'blur' }
  ],
  total_copies: [
    { required: true, message: '请输入总数量', trigger: 'blur' },
    { type: 'number', min: 1, message: '总数量必须大于0', trigger: 'blur' }
  ],
  available_copies: [
    { required: true, message: '请输入可借数量', trigger: 'blur' },
    { type: 'number', min: 0, message: '可借数量不能小于0', trigger: 'blur' }
  ]
}

const getBook = async () => {
  try {
    const response = await request.get(`/api/v1/book/${route.params.id}`)
    const book = response.data
    Object.assign(bookForm, book)
  } catch (error) {
    ElMessage.error('获取图书信息失败')
  }
}

const getCategories = async () => {
  try {
    const response = await request.get('/api/v1/category')
    categories.value = response.data
  } catch (error) {
    ElMessage.error('获取分类列表失败')
  }
}

const handlePreview = (file) => {
  console.log('Preview file:', file)
}

const handleRemove = (file, fileList) => {
  console.log('Remove file:', file, fileList)
}

const beforeUpload = (file) => {
  const isJPG = file.type === 'image/jpeg'
  const isPNG = file.type === 'image/png'
  const isLt5M = file.size / 1024 / 1024 < 5

  if (!isJPG && !isPNG) {
    ElMessage.error('上传图片只能是 JPG 或 PNG 格式!')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('上传图片大小不能超过 5MB!')
    return false
  }
  return true
}

const handleSubmit = async () => {
  if (!bookFormRef.value) return

  await bookFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        // 验证可借数量
        if (bookForm.available_copies > bookForm.total_copies) {
          ElMessage.error('可借数量不能超过总数量')
          return
        }

        await request.put(`/api/v1/book/${route.params.id}`, bookForm)
        ElMessage.success('更新图书成功')
        router.push('/books')
      } catch (error) {
        ElMessage.error(error.response?.data?.msg || '更新失败')
      } finally {
        loading.value = false
      }
    }
  })
}

const goBack = () => {
  router.push('/books')
}

onMounted(() => {
  getBook()
  getCategories()
})
</script>

<style scoped>
.book-edit-container {
  padding: 20px;
}

.form-tip {
  color: #909399;
  font-size: 12px;
  margin-top: 4px;
}

.upload-demo {
  margin-top: 10px;
}
</style>