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
        <el-descriptions-item label="社会信用代码">{{ company.usc_code }}</el-descriptions-item>
        <el-descriptions-item label="法人代表">{{ company.f_ren || company.legal_rep }}</el-descriptions-item>
        <el-descriptions-item label="注册资本">{{ company.zhuce_money || company.reg_cap }}万元</el-descriptions-item>
        <el-descriptions-item label="成立日期">{{ company.est_date }}</el-descriptions-item>
        <el-descriptions-item label="企业类型">{{ company.qiye_type }}</el-descriptions-item>
        <el-descriptions-item label="企业状态">
          <el-tag :type="company.ope_status === 1 ? 'success' : 'danger'">
            {{ company.ope_status === 1 ? '在营' : company.ope_status === 2 ? '注销' : '未知' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="地址">
          {{ company.ope_address || company.reg_address }}
        </el-descriptions-item>
        <el-descriptions-item label="经营范围" :span="2">
          {{ company.jing_fan || company.ope_scope }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card style="margin-top: 20px;">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span>风险指标</span>
          <el-tag :type="riskColor" size="large">{{ riskLevel }}</el-tag>
        </div>
      </template>
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="risk-item">
            <div class="risk-label">近1年立案次数</div>
            <div class="risk-value">{{ company.li_an_1 || 0 }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="risk-item">
            <div class="risk-label">近2年立案次数</div>
            <div class="risk-value">{{ company.li_an_2 || 0 }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="risk-item">
            <div class="risk-label">近3年立案次数</div>
            <div class="risk-value">{{ company.li_an_3 || 0 }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="risk-item">
            <div class="risk-label">风险评分</div>
            <div class="risk-value" :style="{ color: riskScoreColor }">{{ riskScore }}</div>
          </div>
        </el-col>
      </el-row>
      
      <el-divider />
      
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="risk-item">
            <div class="risk-label">近3年被执行次数</div>
            <div class="risk-value">{{ company.zhi_3 || 0 }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="risk-item">
            <div class="risk-label">近3年被裁判次数</div>
            <div class="risk-value">{{ company.cai_3 || 0 }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="risk-item">
            <div class="risk-label">近3年涉案金额</div>
            <div class="risk-value">{{ company.s_an_3 || 0 }}万</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="risk-item">
            <div class="risk-label">近3年涉案数量</div>
            <div class="risk-value">{{ company.s_an_3 || 0 }}</div>
          </div>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getRatingBasisDetail } from '@/api/company'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const company = ref({})

// 计算风险评分
const riskScore = computed(() => {
  const cai_total = (company.value.cai_1 || 0) + (company.value.cai_2 || 0) + (company.value.cai_3 || 0)
  const zhi_total = (company.value.zhi_1 || 0) + (company.value.zhi_2 || 0) + (company.value.zhi_3 || 0)
  const s_an_total = (company.value.s_an_1 || 0) + (company.value.s_an_2 || 0) + (company.value.s_an_3 || 0)
  const li_an_total = (company.value.li_an_1 || 0) + (company.value.li_an_2 || 0) + (company.value.li_an_3 || 0)
  
  const cai_score = Math.min(cai_total * 5, 100)
  const zhi_score = Math.min(zhi_total * 10, 100)
  const s_an_score = Math.min(s_an_total / 10000, 100)
  const li_an_score = Math.min(li_an_total * 5, 100)
  
  const total_score = cai_score * 0.25 + zhi_score * 0.3 + s_an_score * 0.25 + li_an_score * 0.2
  
  return total_score.toFixed(2)
})

// 计算风险等级
const riskLevel = computed(() => {
  const score = parseFloat(riskScore.value)
  if (score < 30) return '低风险'
  if (score < 60) return '中风险'
  return '高风险'
})

// 风险等级颜色
const riskColor = computed(() => {
  const level = riskLevel.value
  if (level === '低风险') return 'success'
  if (level === '中风险') return 'warning'
  return 'danger'
})

// 风险评分颜色
const riskScoreColor = computed(() => {
  const score = parseFloat(riskScore.value)
  if (score < 30) return '#67C23A'
  if (score < 60) return '#E6A23C'
  return '#F56C6C'
})

const fetchData = async () => {
  loading.value = true
  try {
    const id = route.params.id
    company.value = await getRatingBasisDetail(id)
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
