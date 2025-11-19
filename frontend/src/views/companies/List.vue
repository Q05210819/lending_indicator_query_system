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
        <el-form-item label="注册资金">
          <el-input 
            v-model="searchForm.registered_capital" 
            clearable 
            style="width: 150px;"
          />
        </el-form-item>
        <el-form-item label="企业类型">
          <el-select 
            v-model="searchForm.firm_category" 
            clearable
            style="width: 120px;"
          >
            <el-option label="企业" value="E" />
            <el-option label="个人" value="P" />
          </el-select>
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
        <el-table-column prop="legal_person" label="法人代表" width="120" />
        <el-table-column label="注册资金" width="120" align="right">
          <template #default="{ row }">
            {{ row.registered_capital ? parseFloat(row.registered_capital).toFixed(2) + '万' : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="企业类型" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.firm_category === 'E' ? 'primary' : 'warning'">
              {{ row.firm_category === 'E' ? '企业' : row.firm_category === 'P' ? '个人' : '-' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="firm_type" label="企业类型编码" width="120" show-overflow-tooltip />
        <el-table-column prop="credit_code" label="社会信用代码" width="200" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === '在营' ? 'success' : 'danger'">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button type="primary" link @click="handleAssess(row)">评估</el-button>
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
import { getCompanyList } from '@/api/company'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])

const searchForm = ref({
  name: '',
  legal_person: '',
  registered_capital: '',
  firm_category: ''
})

const pagination = ref({
  page: 1,
  pageSize: 10,
  total: 0
})

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.pageSize,
      ...searchForm.value
    }
    const res = await getCompanyList(params)
    tableData.value = res.results
    pagination.value.total = res.count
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
    registered_capital: '', 
    firm_category: '' 
  }
  handleSearch()
}

const handleView = (row) => {
  router.push(`/companies/${row.id}`)
}

const handleAssess = (row) => {
  router.push({ path: '/risk-assessment', query: { companyId: row.id } })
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
