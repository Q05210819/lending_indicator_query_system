<template>
  <div class="company-list">
    <el-card>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="企业名称">
          <el-input 
            v-model="searchForm.name" 
            clearable 
            style="width: 200px;"
          />
        </el-form-item>
        <el-form-item label="法人代表">
          <el-input 
            v-model="searchForm.legal_person" 
            clearable 
            style="width: 150px;"
          />
        </el-form-item>
        <el-form-item label="信用代码">
          <el-input 
            v-model="searchForm.usc_code" 
            clearable 
            style="width: 180px;"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch" icon="Search">查询</el-button>
          <el-button @click="handleReset" icon="Refresh">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table 
        :data="tableData" 
        v-loading="loading" 
        style="width: 100%"
        stripe
        border
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="name" label="企业名称" min-width="200" show-overflow-tooltip />
        <el-table-column prop="f_ren" label="法人代表" width="120" />
        <el-table-column label="注册资金" width="120" align="right">
          <template #default="{ row }">
            {{ row.zhuce_money ? parseFloat(row.zhuce_money).toFixed(2) + '万' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="qiye_type" label="企业类型" width="150" show-overflow-tooltip />
        <el-table-column prop="usc_code" label="社会信用代码" width="200" show-overflow-tooltip />
        <el-table-column label="立案次数" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.li_an_3 === 0 ? 'success' : row.li_an_3 <= 5 ? 'warning' : 'danger'">
              {{ row.li_an_3 || 0 }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="风险等级" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.risk_level === '低风险' ? 'success' : row.risk_level === '中风险' ? 'warning' : 'danger'">
              {{ row.risk_level }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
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
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getRatingBasisList } from '@/api/company'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])

const searchForm = ref({
  name: '',
  legal_person: '',
  usc_code: ''
})

const pagination = ref({
  page: 1,
  pageSize: 10,
  total: 0
})

const fetchData = async () => {
  loading.value = true
  const startTime = Date.now()
  
  try {
    // 只传递有值的搜索参数，减少查询复杂度
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.pageSize
    }
    
    if (searchForm.value.name) params.name = searchForm.value.name
    if (searchForm.value.legal_person) params.legal_person = searchForm.value.legal_person
    if (searchForm.value.usc_code) params.usc_code = searchForm.value.usc_code
    
    console.log('正在请求企业列表...', params)
    const res = await getRatingBasisList(params)
    
    const loadTime = Date.now() - startTime
    console.log(`企业列表加载完成，耗时: ${loadTime}ms`, res)
    
    tableData.value = res.results || []
    pagination.value.total = res.count || 0
    
    // 如果加载时间超过3秒，提示用户
    if (loadTime > 3000) {
      ElMessage.warning('数据加载较慢，建议使用搜索条件筛选')
    }
  } catch (error) {
    console.error('获取企业列表失败:', error)
    if (error.code === 'ECONNABORTED') {
      ElMessage.error('请求超时，请稍后重试或使用搜索条件筛选')
    } else {
      ElMessage.error('获取企业列表失败: ' + (error.message || '请检查网络连接'))
    }
    tableData.value = []
    pagination.value.total = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.value.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.value = { 
    name: '', 
    legal_person: '', 
    usc_code: '' 
  }
  handleSearch()
}

const handleView = (row) => {
  router.push(`/companies/${row.id}`)
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.company-list {
  padding: 20px;
}

.search-form {
  margin-bottom: 20px;
}
</style>
