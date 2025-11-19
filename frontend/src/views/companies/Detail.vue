<template>
  <div class="company-detail">
    <el-card v-loading="loading">
      <template #header>
        <div class="card-header">
          <span>企业详情</span>
          <el-button type="primary" @click="handleAssess">风险评估</el-button>
        </div>
      </template>

      <el-descriptions :column="2" border>
        <el-descriptions-item label="企业名称">{{ company.name }}</el-descriptions-item>
        <el-descriptions-item label="社会信用代码">{{ company.credit_code }}</el-descriptions-item>
        <el-descriptions-item label="法人代表">{{ company.legal_person }}</el-descriptions-item>
        <el-descriptions-item label="注册资本">{{ company.registered_capital }}万元</el-descriptions-item>
        <el-descriptions-item label="成立日期">{{ company.establishment_date }}</el-descriptions-item>
        <el-descriptions-item label="企业类型">{{ company.company_type }}</el-descriptions-item>
        <el-descriptions-item label="企业状态">
          <el-tag :type="company.status === '在营' ? 'success' : 'danger'">
            {{ company.status }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="地址">
          {{ company.province }} {{ company.city }} {{ company.district }} {{ company.address }}
        </el-descriptions-item>
        <el-descriptions-item label="经营范围" :span="2">
          {{ company.business_scope }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card style="margin-top: 20px;" v-if="company.risk_indicator">
      <template #header>
        <span>风险指标</span>
      </template>
      <el-row :gutter="20">
        <el-col :span="8">
          <div class="risk-item">
            <div class="risk-label">近1年立案次数</div>
            <div class="risk-value">{{ company.risk_indicator.case_count_1y }}</div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="risk-item">
            <div class="risk-label">近2年立案次数</div>
            <div class="risk-value">{{ company.risk_indicator.case_count_2y }}</div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="risk-item">
            <div class="risk-label">近3年立案次数</div>
            <div class="risk-value">{{ company.risk_indicator.case_count_3y }}</div>
          </div>
        </el-col>
      </el-row>
    </el-card>

    <el-card style="margin-top: 20px;">
      <template #header>
        <span>立案信息</span>
      </template>
      <el-table :data="cases" style="width: 100%">
        <el-table-column prop="case_number" label="案号" width="180" />
        <el-table-column prop="case_date" label="立案日期" width="120" />
        <el-table-column prop="case_reason" label="案由" min-width="150" />
        <el-table-column prop="court" label="法院" min-width="150" />
        <el-table-column prop="role" label="涉案角色" width="100" />
        <el-table-column prop="amount" label="涉案金额" width="120" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getCompanyDetail, getCompanyCases } from '@/api/company'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const company = ref({})
const cases = ref([])

const fetchData = async () => {
  loading.value = true
  try {
    const id = route.params.id
    company.value = await getCompanyDetail(id)
    cases.value = await getCompanyCases(id)
  } finally {
    loading.value = false
  }
}

const handleAssess = () => {
  router.push({ path: '/risk-assessment', query: { companyId: company.value.id } })
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.company-detail {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.risk-item {
  text-align: center;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
}

.risk-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.risk-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}
</style>
