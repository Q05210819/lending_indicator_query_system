<template>
  <div class="risk-reports">
    <el-card>
      <el-table :data="tableData" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="company_info.name" label="企业名称" min-width="200" />
        <el-table-column prop="risk_score" label="风险得分" width="100" />
        <el-table-column prop="risk_level" label="风险等级" width="100">
          <template #default="{ row }">
            <el-tag :type="getRiskLevelType(row.risk_level)">
              {{ getRiskLevelText(row.risk_level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="suggestion" label="放贷建议" width="120">
          <template #default="{ row }">
            <el-tag :type="getSuggestionType(row.suggestion)">
              {{ getSuggestionText(row.suggestion) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="assessor_name" label="评估人" width="100" />
        <el-table-column prop="created_at" label="评估时间" width="180" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button type="primary" link @click="handleExport(row)" :loading="exportingId === row.id">导出</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        :page-size="pagination.pageSize"
        :total="pagination.total"
        layout="total, prev, pager, next, jumper"
        @current-change="fetchData"
        style="margin-top: 20px; justify-content: flex-end;"
      />
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="风险评估报告详情"
      width="800px"
      :close-on-click-modal="false"
    >
      <div v-if="currentReport" class="report-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="企业名称" :span="2">
            {{ currentReport.company_info?.name }}
          </el-descriptions-item>
          <el-descriptions-item label="社会信用代码" :span="2">
            {{ currentReport.company_info?.credit_code }}
          </el-descriptions-item>
          <el-descriptions-item label="风险得分">
            <span class="score">{{ currentReport.risk_score }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="风险等级">
            <el-tag :type="getRiskLevelType(currentReport.risk_level)">
              {{ getRiskLevelText(currentReport.risk_level) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="放贷建议" :span="2">
            <el-tag :type="getSuggestionType(currentReport.suggestion)">
              {{ getSuggestionText(currentReport.suggestion) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="立案次数得分">
            {{ currentReport.case_score }}
          </el-descriptions-item>
          <el-descriptions-item label="涉案金额得分">
            {{ currentReport.amount_score }}
          </el-descriptions-item>
          <el-descriptions-item label="执行记录得分">
            {{ currentReport.execution_score }}
          </el-descriptions-item>
          <el-descriptions-item label="裁判结果得分">
            {{ currentReport.judgment_score }}
          </el-descriptions-item>
          <el-descriptions-item label="评估人">
            {{ currentReport.assessor_name }}
          </el-descriptions-item>
          <el-descriptions-item label="评估时间">
            {{ currentReport.created_at }}
          </el-descriptions-item>
        </el-descriptions>

        <div v-if="currentReport.report_content" class="report-content">
          <h3>评估报告内容</h3>
          <pre>{{ currentReport.report_content }}</pre>
        </div>
      </div>

      <template #footer>
        <el-button @click="dialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="handleExport(currentReport)" :loading="exportingId === currentReport?.id">
          导出 PDF
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getRiskAssessmentList, getRiskAssessmentDetail, deleteRiskAssessment } from '@/api/risk'
import request from '@/api/request'

const loading = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const currentReport = ref(null)
const exportingId = ref(null)

const pagination = ref({
  page: 1,
  pageSize: 10,
  total: 0
})

const fetchData = async () => {
  loading.value = true
  try {
    const res = await getRiskAssessmentList({
      page: pagination.value.page,
      page_size: pagination.value.pageSize
    })
    tableData.value = res.results
    pagination.value.total = res.count
  } finally {
    loading.value = false
  }
}

const handleView = async (row) => {
  try {
    const detail = await getRiskAssessmentDetail(row.id)
    currentReport.value = detail
    dialogVisible.value = true
  } catch (error) {
    ElMessage.error('获取详情失败')
  }
}

const handleExport = async (row) => {
  exportingId.value = row.id
  try {
    // 使用 blob 方式下载 PDF
    const response = await request({
      url: `/risk-assessments/${row.id}/export_pdf/`,
      method: 'get',
      responseType: 'blob'
    })
    
    // 创建下载链接
    const blob = new Blob([response], { type: 'application/pdf' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `风险评估报告_${row.company_info?.name || row.id}_${new Date().getTime()}.pdf`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    
    ElMessage.success('PDF 下载成功')
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('PDF 导出失败，请稍后重试')
  } finally {
    exportingId.value = null
  }
}

const getRiskLevelText = (level) => {
  const map = { low: '低风险', medium: '中风险', high: '高风险' }
  return map[level] || level
}

const getRiskLevelType = (level) => {
  const map = { low: 'success', medium: 'warning', high: 'danger' }
  return map[level] || 'info'
}

const getSuggestionText = (suggestion) => {
  const map = { approve: '建议授信', review: '谨慎授信', reject: '暂缓授信' }
  return map[suggestion] || suggestion
}

const getSuggestionType = (suggestion) => {
  const map = { approve: 'success', review: 'warning', reject: 'danger' }
  return map[suggestion] || 'info'
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除企业"${row.company_info?.name}"的风险评估报告吗？`,
      '删除确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    await deleteRiskAssessment(row.id)
    ElMessage.success('删除成功')
    
    // 如果当前页只有一条数据且不是第一页，则返回上一页
    if (tableData.value.length === 1 && pagination.value.page > 1) {
      pagination.value.page--
    }
    
    // 重新加载数据
    await fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败，请稍后重试')
    }
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.risk-reports {
  padding: 20px;
}

.report-detail .score {
  font-size: 24px;
  font-weight: bold;
  color: #409EFF;
}

.report-content {
  margin-top: 20px;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 4px;
}

.report-content h3 {
  margin: 0 0 10px 0;
  font-size: 16px;
  color: #333;
}

.report-content pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  margin: 0;
  font-family: inherit;
  line-height: 1.6;
}
</style>
