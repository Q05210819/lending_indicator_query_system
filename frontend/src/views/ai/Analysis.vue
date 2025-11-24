<template>
  <div class="ai-analysis-container">
    <el-card class="analysis-card">
      <template #header>
        <div class="card-header">
          <span>🤖 AI 智能放贷分析</span>
          <el-button type="primary" size="small" @click="showHistory">
            查看历史记录
          </el-button>
        </div>
      </template>

      <el-form
        :model="form"
        :rules="rules"
        ref="formRef"
        label-width="140px"
        class="analysis-form"
      >
        <el-divider content-position="left">企业基本信息</el-divider>
        
        <el-form-item label="企业名称" prop="company_name">
          <el-input
            v-model="form.company_name"
            placeholder="请输入企业名称"
            clearable
          />
        </el-form-item>

        <el-form-item label="注册资本" prop="registered_capital">
          <el-input
            v-model.number="form.registered_capital"
            placeholder="请输入注册资本"
            clearable
          >
            <template #append>万元</template>
          </el-input>
        </el-form-item>

        <el-form-item label="成立时间" prop="establishment_date">
          <el-date-picker
            v-model="form.establishment_date"
            type="date"
            placeholder="选择成立时间"
            style="width: 100%"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>

        <el-form-item label="经营范围" prop="business_scope">
          <el-input
            v-model="form.business_scope"
            type="textarea"
            :rows="3"
            placeholder="请输入经营范围"
          />
        </el-form-item>

        <el-divider content-position="left">风险指标（近1年）</el-divider>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="立案次数" prop="case_count_1y">
              <el-input-number
                v-model="form.case_count_1y"
                :min="0"
                :max="999"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="涉案金额" prop="case_amount_1y">
              <el-input-number
                v-model="form.case_amount_1y"
                :min="0"
                :precision="2"
                style="width: 100%"
              >
                <template #suffix>万元</template>
              </el-input-number>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="被执行次数" prop="execution_count_1y">
              <el-input-number
                v-model="form.execution_count_1y"
                :min="0"
                :max="999"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="被裁判次数" prop="judgment_count_1y">
              <el-input-number
                v-model="form.judgment_count_1y"
                :min="0"
                :max="999"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item>
          <el-button
            type="primary"
            size="large"
            @click="submitAnalysis"
            :loading="analyzing"
            style="width: 200px"
          >
            <el-icon><MagicStick /></el-icon>
            开始AI分析
          </el-button>
          <el-button size="large" @click="resetForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- AI分析结果 -->
    <el-card v-if="analysisResult" class="result-card" v-loading="analyzing">
      <template #header>
        <div class="result-header">
          <span>📊 AI 分析结果</span>
          <div>
            <el-tag :type="getRiskLevelType(analysisResult.risk_level)" size="large">
              {{ analysisResult.risk_level }}
            </el-tag>
            <el-tag
              :type="getSuggestionType(analysisResult.lending_suggestion)"
              size="large"
              style="margin-left: 10px"
            >
              {{ analysisResult.lending_suggestion }}
            </el-tag>
          </div>
        </div>
      </template>

      <div class="analysis-content">
        <pre>{{ analysisResult.analysis }}</pre>
      </div>

      <div class="result-actions">
        <el-button type="primary" @click="exportReport">
          <el-icon><Download /></el-icon>
          导出报告
        </el-button>
        <el-button @click="copyResult">
          <el-icon><CopyDocument /></el-icon>
          复制结果
        </el-button>
      </div>
    </el-card>

    <!-- 历史记录对话框 -->
    <el-dialog
      v-model="historyVisible"
      title="分析历史记录"
      width="80%"
      :close-on-click-modal="false"
    >
      <el-table :data="historyList" v-loading="loadingHistory">
        <el-table-column prop="company_name" label="企业名称" width="200" />
        <el-table-column prop="risk_level" label="风险等级" width="100">
          <template #default="{ row }">
            <el-tag :type="getRiskLevelType(row.risk_level)" size="small">
              {{ row.risk_level }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="lending_suggestion" label="放贷建议" width="120">
          <template #default="{ row }">
            <el-tag :type="getSuggestionType(row.lending_suggestion)" size="small">
              {{ row.lending_suggestion }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="分析时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewDetail(row)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { MagicStick, Download, CopyDocument } from '@element-plus/icons-vue'
import request from '@/api/request'

const formRef = ref(null)
const analyzing = ref(false)
const analysisResult = ref(null)
const historyVisible = ref(false)
const historyList = ref([])
const loadingHistory = ref(false)

const form = reactive({
  company_name: '',
  registered_capital: null,
  establishment_date: '',
  business_scope: '',
  case_count_1y: 0,
  case_amount_1y: 0,
  execution_count_1y: 0,
  judgment_count_1y: 0
})

const rules = {
  company_name: [
    { required: true, message: '请输入企业名称', trigger: 'blur' }
  ]
}

// 提交分析
const submitAnalysis = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      analyzing.value = true
      analysisResult.value = null
      
      try {
        const response = await request.post('/ai-analysis/analyze/', form)
        
        if (response.success) {
          analysisResult.value = response
          ElMessage.success('AI分析完成！')
          
          // 滚动到结果区域
          setTimeout(() => {
            document.querySelector('.result-card')?.scrollIntoView({ 
              behavior: 'smooth' 
            })
          }, 100)
        } else {
          ElMessage.error(response.error || 'AI分析失败')
        }
      } catch (error) {
        console.error('AI分析失败:', error)
        ElMessage.error(error.response?.data?.error || 'AI分析失败，请稍后重试')
      } finally {
        analyzing.value = false
      }
    }
  })
}

// 重置表单
const resetForm = () => {
  formRef.value?.resetFields()
  analysisResult.value = null
}

// 获取风险等级类型
const getRiskLevelType = (level) => {
  const typeMap = {
    '低风险': 'success',
    '中风险': 'warning',
    '高风险': 'danger'
  }
  return typeMap[level] || 'info'
}

// 获取建议类型
const getSuggestionType = (suggestion) => {
  const typeMap = {
    '建议放贷': 'success',
    '谨慎放贷': 'warning',
    '不建议放贷': 'danger'
  }
  return typeMap[suggestion] || 'info'
}

// 导出报告
const exportReport = () => {
  const content = `
企业名称：${form.company_name}
分析时间：${new Date().toLocaleString()}

${analysisResult.value.analysis}
  `.trim()
  
  const blob = new Blob([content], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${form.company_name}_AI分析报告_${Date.now()}.txt`
  link.click()
  URL.revokeObjectURL(url)
  
  ElMessage.success('报告已导出')
}

// 复制结果
const copyResult = () => {
  navigator.clipboard.writeText(analysisResult.value.analysis)
    .then(() => {
      ElMessage.success('已复制到剪贴板')
    })
    .catch(() => {
      ElMessage.error('复制失败')
    })
}

// 显示历史记录
const showHistory = async () => {
  historyVisible.value = true
  loadingHistory.value = true
  
  try {
    const response = await request.get('/ai-analysis/history/')
    historyList.value = response
  } catch (error) {
    ElMessage.error('加载历史记录失败')
  } finally {
    loadingHistory.value = false
  }
}

// 查看详情
const viewDetail = async (row) => {
  try {
    console.log('[DEBUG] 查看详情，记录ID:', row.id)
    const response = await request.get(`/ai-analysis/${row.id}/`)
    console.log('[DEBUG] 获取到的数据:', response)
    
    // 构建详情内容
    const detailContent = `
企业名称：${response.company_name}
注册资本：${response.registered_capital || '未知'} 万元
成立时间：${response.establishment_date || '未知'}
经营范围：${response.business_scope || '未知'}

风险指标（近1年）：
- 立案次数：${response.case_count_1y} 次
- 涉案金额：${response.case_amount_1y} 万元
- 被执行次数：${response.execution_count_1y} 次
- 被裁判次数：${response.judgment_count_1y} 次

风险等级：${response.risk_level}
放贷建议：${response.lending_suggestion}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

${response.ai_response}
    `.trim()
    
    ElMessageBox.alert(detailContent, `${row.company_name} - 分析详情`, {
      confirmButtonText: '关闭',
      customClass: 'detail-dialog'
    })
  } catch (error) {
    console.error('[ERROR] 加载详情失败:', error)
    console.error('[ERROR] 错误响应:', error.response)
    ElMessage.error(error.response?.data?.error || '加载详情失败')
  }
}

// 格式化日期
const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleString('zh-CN')
}
</script>

<style scoped>
.ai-analysis-container {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.analysis-card,
.result-card {
  margin-bottom: 20px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 18px;
  font-weight: bold;
}

.analysis-form {
  max-width: 800px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 18px;
  font-weight: bold;
}

.analysis-content {
  background: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.analysis-content pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: 'Microsoft YaHei', Arial, sans-serif;
  font-size: 14px;
  line-height: 1.8;
  margin: 0;
  color: #333;
}

.result-actions {
  text-align: center;
}

:deep(.detail-dialog) {
  max-width: 800px;
}

:deep(.detail-dialog .el-message-box__message) {
  white-space: pre-wrap;
  word-wrap: break-word;
  max-height: 600px;
  overflow-y: auto;
}
</style>
