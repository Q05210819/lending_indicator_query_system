<template>
  <div class="data-import">
    <el-card>
      <template #header>
        <span>企业数据导入</span>
      </template>

      <el-alert
        title="导入说明"
        type="info"
        :closable="false"
        style="margin-bottom: 20px;"
      >
        <p>1. 支持 CSV 格式文件</p>
        <p>2. 文件必须包含以下字段：firm_name（企业名称）、usc_code（统一社会信用代码）</p>
        <p>3. 系统会自动跳过已存在的企业（根据社会信用代码判断）</p>
        <p>4. 建议单次导入不超过 10000 条数据</p>
      </el-alert>

      <el-upload
        ref="uploadRef"
        class="upload-demo"
        drag
        :action="uploadUrl"
        :headers="uploadHeaders"
        :on-success="handleSuccess"
        :on-error="handleError"
        :before-upload="beforeUpload"
        :limit="1"
        accept=".csv"
        :auto-upload="false"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          将文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            只能上传 CSV 文件，且不超过 100MB
          </div>
        </template>
      </el-upload>

      <div style="margin-top: 20px;">
        <el-button type="primary" @click="handleUpload" :loading="uploading">
          开始导入
        </el-button>
        <el-button @click="handleClear">清空</el-button>
      </div>

      <el-divider v-if="importResult" />

      <div v-if="importResult" class="result-container">
        <el-result
          :icon="importResult.error_count === 0 ? 'success' : 'warning'"
          :title="importResult.message"
        >
          <template #sub-title>
            <div>
              <p>成功导入：{{ importResult.success_count }} 条</p>
              <p v-if="importResult.error_count > 0">
                失败：{{ importResult.error_count }} 条
              </p>
            </div>
          </template>
          <template #extra>
            <el-collapse v-if="importResult.errors && importResult.errors.length > 0">
              <el-collapse-item title="查看错误详情" name="1">
                <el-alert
                  v-for="(error, index) in importResult.errors"
                  :key="index"
                  :title="error"
                  type="error"
                  :closable="false"
                  style="margin-bottom: 10px;"
                />
              </el-collapse-item>
            </el-collapse>
          </template>
        </el-result>
      </div>
    </el-card>

    <el-card style="margin-top: 20px;">
      <template #header>
        <span>命令行导入（推荐大文件）</span>
      </template>
      
      <el-alert
        title="对于大文件（超过 50MB），建议使用命令行导入"
        type="warning"
        :closable="false"
        style="margin-bottom: 20px;"
      />

      <el-steps :active="3" finish-status="success">
        <el-step title="上传文件" description="将 CSV 文件放到项目根目录" />
        <el-step title="运行命令" description="python manage.py import_companies 文件名.csv" />
        <el-step title="完成导入" description="等待导入完成" />
      </el-steps>

      <div style="margin-top: 20px;">
        <el-input
          v-model="commandText"
          type="textarea"
          :rows="3"
          readonly
        />
        <el-button
          type="primary"
          style="margin-top: 10px;"
          @click="copyCommand"
        >
          复制命令
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const uploadRef = ref()
const uploading = ref(false)
const importResult = ref(null)

const uploadUrl = '/api/companies/import_data/'
const uploadHeaders = {
  Authorization: `Bearer ${userStore.token}`
}

const commandText = ref('python manage.py import_companies dwd_essential_info_commercial_reg_info.csv --batch-size=1000')

const beforeUpload = (file) => {
  const isCSV = file.name.endsWith('.csv')
  const isLt100M = file.size / 1024 / 1024 < 100

  if (!isCSV) {
    ElMessage.error('只能上传 CSV 文件!')
    return false
  }
  if (!isLt100M) {
    ElMessage.error('文件大小不能超过 100MB!')
    return false
  }
  return true
}

const handleUpload = () => {
  uploading.value = true
  importResult.value = null
  uploadRef.value.submit()
}

const handleSuccess = (response) => {
  uploading.value = false
  importResult.value = response
  ElMessage.success('导入完成')
}

const handleError = (error) => {
  uploading.value = false
  ElMessage.error('导入失败: ' + error.message)
}

const handleClear = () => {
  uploadRef.value.clearFiles()
  importResult.value = null
}

const copyCommand = () => {
  navigator.clipboard.writeText(commandText.value)
  ElMessage.success('命令已复制到剪贴板')
}
</script>

<style scoped>
.data-import {
  padding: 20px;
}

.result-container {
  margin-top: 20px;
}

.upload-demo {
  width: 100%;
}
</style>
