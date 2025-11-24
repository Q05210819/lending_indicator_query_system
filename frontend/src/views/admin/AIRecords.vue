<template>
  <div class="ai-records-container">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #409EFF;">
              <el-icon :size="30"><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics.total_count || 0 }}</div>
              <div class="stat-label">总分析次数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #67C23A;">
              <el-icon :size="30"><SuccessFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ getLowRiskCount() }}</div>
              <div class="stat-label">低风险企业</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #E6A23C;">
              <el-icon :size="30"><WarningFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ getMediumRiskCount() }}</div>
              <div class="stat-label">中风险企业</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #F56C6C;">
              <el-icon :size="30"><CircleCloseFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ getHighRiskCount() }}</div>
              <div class="stat-label">高风险企业</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 筛选和搜索 -->
    <el-card class="filter-card">
      <el-form :inline="true" :model="filters" class="filter-form">
        <el-form-item label="企业名称">
          <el-input
            v-model="filters.company_name"
            placeholder="请输入企业名称"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        
        <el-form-item label="风险等级">
          <el-select
            v-model="filters.risk_level"
            placeholder="请选择"
            clearable
            style="width: 150px"
          >
            <el-option label="低风险" value="低风险" />
            <el-option label="中风险" value="中风险" />
            <el-option label="中高风险" value="中高风险" />
            <el-option label="高风险" value="高风险" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="放贷建议">
          <el-select
            v-model="filters.lending_suggestion"
            placeholder="请选择"
            clearable
            style="width: 150px"
          >
            <el-option label="建议放贷" value="建议放贷" />
            <el-option label="谨慎放贷" value="谨慎放贷" />
            <el-option label="不建议放贷" value="不建议放贷" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="width: 240px"
          />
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
    </el-card>

    <!-- 数据表格 -->
    <el-card class="table-card">
      <el-table
        :data="tableData"
        v-loading="loading"
        style="width: 100%"
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        
        <el-table-column prop="user_name" label="分析用户" width="120" />
        
        <el-table-column prop="company_name" label="企业名称" width="200" show-overflow-tooltip />
        
        <el-table-column prop="registered_capital" label="注册资本" width="120">
          <template #default="{ row }">
            {{ row.registered_capital || '-' }} 万元
          </template>
        </el-table-column>
        
        <el-table-column prop="risk_level" label="风险等级" width="120">
          <template #default="{ row }">
            <el-tag :type="getRiskLevelType(row.risk_level)" size="small">
              {{ row.risk_level }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column prop="lending_suggestion" label="放贷建议" width="130">
          <template #default="{ row }">
            <el-tag :type="getSuggestionType(row.lending_suggestion)" size="small">
              {{ row.lending_suggestion }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="风险指标" width="200">
          <template #default="{ row }">
            <div class="risk-indicators">
              <span>立案: {{ row.case_count_1y }}次</span>
              <span>执行: {{ row.execution_count_1y }}次</span>
            </div>
          </template>
        </el-table-column>
        
        <el-table-column prop="created_at" label="分析时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewDetail(row)">
              查看详情
            </el-button>
            <el-button type="danger" link @click="deleteRecord(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Document,
  SuccessFilled,
  WarningFilled,
  CircleCloseFilled,
  Search,
  Refresh
} from '@element-plus/icons-vue'
import request from '@/api/request'

const loading = ref(false)
const tableData = ref([])
const dateRange = ref([])

const statistics = reactive({
  total_count: 0,
  risk_stats: [],
  suggestion_stats: [],
  user_stats: [],
  daily_stats: []
})

const filters = reactive({
  company_name: '',
  risk_level: '',
  lending_suggestion: ''
})

const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

// 加载统计信息
const loadStatistics = async () => {
  try {
    const response = await request.get('/ai-analysis/statistics/')
    Object.assign(statistics, response)
  } catch (error) {
    console.error('加载统计信息失败:', error)
  }
}

// 加载记录列表
const loadRecords = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...filters
    }
    
    // 添加日期范围
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    
    const response = await request.get('/ai-analysis/all_records/', { params })
    
    tableData.value = response.results || response
    pagination.total = response.count || 0
  } catch (error) {
    ElMessage.error('加载记录失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  loadRecords()
}

// 重置
const handleReset = () => {
  filters.company_name = ''
  filters.risk_level = ''
  filters.lending_suggestion = ''
  dateRange.value = []
  pagination.page = 1
  loadRecords()
}

// 分页
const handlePageChange = (page) => {
  pagination.page = page
  loadRecords()
}

const handleSizeChange = (size) => {
  pagination.pageSize = size
  pagination.page = 1
  loadRecords()
}

// 获取风险等级类型
const getRiskLevelType = (level) => {
  const typeMap = {
    '低风险': 'success',
    '中风险': 'warning',
    '中高风险': 'warning',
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

// 统计数据计算
const getLowRiskCount = () => {
  const stat = statistics.risk_stats.find(s => s.risk_level === '低风险')
  return stat ? stat.count : 0
}

const getMediumRiskCount = () => {
  const stat1 = statistics.risk_stats.find(s => s.risk_level === '中风险')
  const stat2 = statistics.risk_stats.find(s => s.risk_level === '中高风险')
  return (stat1 ? stat1.count : 0) + (stat2 ? stat2.count : 0)
}

const getHighRiskCount = () => {
  const stat = statistics.risk_stats.find(s => s.risk_level === '高风险')
  return stat ? stat.count : 0
}

// 查看详情
const viewDetail = async (row) => {
  try {
    const response = await request.get(`/ai-analysis/${row.id}/`)
    
    const detailContent = `
企业名称：${response.company_name}
分析用户：${response.user_name}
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
    ElMessage.error('加载详情失败')
  }
}

// 删除记录
const deleteRecord = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除 "${row.company_name}" 的分析记录吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await request.delete(`/ai-analysis/${row.id}/`)
    ElMessage.success('删除成功')
    loadRecords()
    loadStatistics()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 格式化日期
const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleString('zh-CN')
}

onMounted(() => {
  loadStatistics()
  loadRecords()
})
</script>

<style scoped>
.ai-records-container {
  padding: 20px;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  cursor: pointer;
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  line-height: 1;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.filter-card,
.table-card {
  margin-bottom: 20px;
}

.filter-form {
  margin: 0;
}

.risk-indicators {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: #606266;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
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
