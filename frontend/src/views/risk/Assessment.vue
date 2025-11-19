<template>
  <div class="risk-assessment">
    <el-card>
      <template #header>
        <span>风险评估</span>
      </template>

      <el-form :model="form" label-width="120px">
        <el-form-item label="选择企业">
          <el-select
            v-model="form.company_id"
            filterable
            remote
            placeholder="请输入企业名称搜索"
            :remote-method="searchCompanies"
            :loading="searching"
            style="width: 100%"
          >
            <el-option
              v-for="item in companies"
              :key="item.id"
              :label="item.name"
              :value="item.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleAssess" :loading="loading">
            开始评估
          </el-button>
        </el-form-item>
      </el-form>

      <el-divider v-if="result" />

      <div v-if="result" class="result-container">
        <el-result
          :icon="result.risk_level === 'low' ? 'success' : result.risk_level === 'medium' ? 'warning' : 'error'"
          :title="`风险等级：${getRiskLevelText(result.risk_level)}`"
          :sub-title="`综合风险得分：${result.risk_score}分`"
        >
          <template #extra>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="立案次数得分">{{ result.case_score }}</el-descriptions-item>
              <el-descriptions-item label="涉案金额得分">{{ result.amount_score }}</el-descriptions-item>
              <el-descriptions-item label="执行记录得分">{{ result.execution_score }}</el-descriptions-item>
              <el-descriptions-item label="裁判结果得分">{{ result.judgment_score }}</el-descriptions-item>
              <el-descriptions-item label="放贷建议" :span="2">
                <el-tag :type="getSuggestionType(result.suggestion)">
                  {{ getSuggestionText(result.suggestion) }}
                </el-tag>
              </el-descriptions-item>
            </el-descriptions>

            <div style="margin-top: 20px;">
              <el-button type="primary" @click="handleExport">导出PDF报告</el-button>
              <el-button @click="handleViewReport">查看详细报告</el-button>
            </div>
          </template>
        </el-result>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getCompanyList } from '@/api/company'
import { assessRisk, exportPdfReport } from '@/api/risk'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const searching = ref(false)
const companies = ref([])
const result = ref(null)

const form = ref({
  company_id: null
})

const searchCompanies = async (query) => {
  if (query) {
    searching.value = true
    try {
      const res = await getCompanyList({ search: query })
      companies.value = res.results
    } finally {
      searching.value = false
    }
  }
}

const handleAssess = async () => {
  if (!form.value.company_id) {
    ElMessage.warning('请选择企业')
    return
  }

  loading.value = true
  try {
    result.value = await assessRisk(form.value)
    ElMessage.success('评估完成')
  } finally {
    loading.value = false
  }
}

const handleExport = async () => {
  if (!result.value) return
  try {
    await exportPdfReport(result.value.id)
    ElMessage.success('报告导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

const handleViewReport = () => {
  router.push('/risk-reports')
}

const getRiskLevelText = (level) => {
  const map = { low: '低风险', medium: '中风险', high: '高风险' }
  return map[level] || level
}

const getSuggestionText = (suggestion) => {
  const map = { approve: '建议授信', review: '谨慎授信', reject: '暂缓授信' }
  return map[suggestion] || suggestion
}

const getSuggestionType = (suggestion) => {
  const map = { approve: 'success', review: 'warning', reject: 'danger' }
  return map[suggestion] || 'info'
}

onMounted(() => {
  if (route.query.companyId) {
    form.value.company_id = parseInt(route.query.companyId)
  }
})
</script>

<style scoped>
.risk-assessment {
  padding: 20px;
}

.result-container {
  margin-top: 20px;
}
</style>
