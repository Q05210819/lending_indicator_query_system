<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6" v-for="item in stats" :key="item.title">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" :style="{ background: item.color }">
              <el-icon :size="30"><component :is="item.icon" /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ item.value }}</div>
              <div class="stat-title">{{ item.title }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row style="margin-top: 20px;">
      <el-col :span="24">
        <el-card class="chart-card">
          <div ref="chartRef2" style="height: 400px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>最近企业立案次数统计</span>
          </template>
          <el-table 
            :data="recentCompanies" 
            style="width: 100%"
            stripe
            v-loading="recentCompanies.length === 0"
          >
            <el-table-column prop="id" label="#" width="100" align="center" />
            <el-table-column prop="name" label="公司名称" min-width="300" show-overflow-tooltip />
            <el-table-column prop="year1" label="近1年" align="center" width="120" />
            <el-table-column prop="year2" label="近2年" align="center" width="120" />
            <el-table-column prop="year3" label="近3年" align="center" width="120" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'
import { OfficeBuilding, Document, Warning, TrendCharts } from '@element-plus/icons-vue'
import { getStatistics } from '@/api/company'

const stats = ref([
  { title: '企业数量', value: '加载中...', icon: OfficeBuilding, color: '#409EFF' },
  { title: '授信企业', value: '加载中...', icon: Document, color: '#67C23A' },
  { title: '实施企业', value: '加载中...', icon: Warning, color: '#E6A23C' },
  { title: '累计金额', value: '加载中...', icon: TrendCharts, color: '#F56C6C' }
])

const currentYear = ref(3) // 默认显示近3年数据

const recentCompanies = ref([])
const chartRef2 = ref()
const statisticsData = ref(null)

// 格式化数字
const formatNumber = (num) => {
  if (num >= 10000) {
    return (num / 10000).toFixed(2) + '万'
  }
  return num.toString()
}

// 格式化金额
const formatAmount = (amount) => {
  if (amount >= 100000000) {
    return (amount / 100000000).toFixed(2) + '亿'
  } else if (amount >= 10000) {
    return (amount / 10000).toFixed(2) + '万'
  }
  return amount.toFixed(2)
}

// 加载统计数据
const loadStatistics = async () => {
  try {
    const data = await getStatistics()
    statisticsData.value = data
    
    // 更新统计卡片
    stats.value = [
      { 
        title: '企业数量', 
        value: formatNumber(data.total_companies), 
        icon: OfficeBuilding, 
        color: '#409EFF' 
      },
      { 
        title: '授信企业', 
        value: formatNumber(data.credit_companies), 
        icon: Document, 
        color: '#67C23A' 
      },
      { 
        title: '实施企业', 
        value: formatNumber(data.execution_companies), 
        icon: Warning, 
        color: '#E6A23C' 
      },
      { 
        title: '累计金额', 
        value: formatAmount(data.total_registered_capital), 
        icon: TrendCharts, 
        color: '#F56C6C' 
      }
    ]
    
    // 更新最近企业列表
    recentCompanies.value = data.recent_companies
    
    // 初始化图表
    initCharts(data)
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

const initCharts = (data) => {
  // 获取当前年份的数据
  const getYearData = (year) => {
    const suffix = `_${year}y`
    return {
      case: data[`total_case${suffix}`] || 0,
      filing: data[`total_filing${suffix}`] || 0,
      execution: data[`total_execution${suffix}`] || 0,
      judgment: data[`total_judgment${suffix}`] || 0
    }
  }
  
  const year3Data = getYearData(3)
  
  // 图表配置
  const chart2 = echarts.init(chartRef2.value)
  chart2.setOption({
    title: {
      text: '统计信息',
      left: 'center',
      top: '3%',
      textStyle: { fontSize: 16, fontWeight: 'bold', color: '#333' }
    },
    grid: {
      left: '8%',
      right: '8%',
      top: '15%',
      bottom: '10%',
      containLabel: true
    },
    tooltip: { 
      trigger: 'axis',
      formatter: '{b}: {c}',
      axisPointer: {
        type: 'shadow'
      }
    },
    xAxis: { 
      type: 'category',
      data: ['涉案次数', '立案次数', '被执行次数', '被裁判次数'],
      axisLabel: {
        interval: 0,
        rotate: 0,
        fontSize: 13,
        color: '#666',
        margin: 12
      },
      axisLine: {
        lineStyle: { color: '#ddd' }
      },
      axisTick: {
        alignWithLabel: true
      }
    },
    yAxis: { 
      type: 'value',
      axisLabel: {
        fontSize: 12,
        color: '#666',
        formatter: (value) => {
          if (value >= 10000000) {
            return (value / 10000000).toFixed(0) + '千万'
          } else if (value >= 10000) {
            return (value / 10000).toFixed(0) + '万'
          }
          return value
        }
      },
      splitLine: {
        lineStyle: { color: '#f0f0f0' }
      }
    },
    series: [{
      data: [
        year3Data.case,
        year3Data.filing,
        year3Data.execution,
        year3Data.judgment
      ],
      type: 'bar',
      barWidth: '35%',
      itemStyle: { 
        color: '#F56C6C',
        borderRadius: [6, 6, 0, 0]
      },
      label: {
        show: true,
        position: 'top',
        fontSize: 13,
        fontWeight: 'bold',
        color: '#333',
        formatter: (params) => {
          return params.value.toLocaleString()
        }
      }
    }]
  })
  
  // 响应式调整
  window.addEventListener('resize', () => {
    chart2.resize()
  })
}

onMounted(() => {
  loadStatistics()
})
</script>

<style scoped>
.dashboard {
  padding: 20px;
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
  gap: 20px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #333;
}

.stat-title {
  font-size: 14px;
  color: #999;
  margin-top: 5px;
}

.chart-card {
  height: 100%;
}

.chart-card :deep(.el-card__body) {
  padding: 10px;
}
</style>
