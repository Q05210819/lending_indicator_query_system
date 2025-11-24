<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="20">
      <el-col :span="6" v-for="(item, index) in stats" :key="item.title">
        <!-- 骨架屏 -->
        <SkeletonCard v-if="loading" />
        <!-- 实际内容 -->
        <el-card v-else class="stat-card" :style="{ animationDelay: `${index * 0.1}s` }">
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

    <!-- 图表 -->
    <el-row style="margin-top: 20px;">
      <el-col :span="24">
        <el-card class="chart-card">
          <ChartSkeleton v-if="loading" />
          <div v-else ref="chartRef2" style="height: 400px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 企业列表 -->
    <el-row style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>最近企业立案次数统计</span>
              <el-button 
                v-if="!loading" 
                size="small" 
                type="primary" 
                :icon="Refresh" 
                @click="refreshData"
                :loading="refreshing"
              >
                刷新数据
              </el-button>
            </div>
          </template>
          <el-table 
            :data="recentCompanies" 
            style="width: 100%"
            stripe
            v-loading="loading"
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
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { OfficeBuilding, Document, Warning, TrendCharts, Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getStatistics } from '@/api/company'
import SkeletonCard from '@/components/SkeletonCard.vue'
import ChartSkeleton from '@/components/ChartSkeleton.vue'

const loading = ref(true)
const refreshing = ref(false)

const stats = ref([
  { title: '企业数量', value: '0', icon: OfficeBuilding, color: '#409EFF' },
  { title: '授信企业', value: '0', icon: Document, color: '#67C23A' },
  { title: '实施企业', value: '0', icon: Warning, color: '#E6A23C' },
  { title: '累计金额', value: '0', icon: TrendCharts, color: '#F56C6C' }
])

const recentCompanies = ref([])
const chartRef2 = ref()
const statisticsData = ref(null)
let chartInstance = null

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
const loadStatistics = async (showLoading = true) => {
  if (showLoading) {
    loading.value = true
  }
  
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
    
    // 先关闭 loading，让 DOM 渲染
    loading.value = false
    
    // 等待 DOM 更新后再初始化图表
    await nextTick()
    await new Promise(resolve => setTimeout(resolve, 50))
    
    // 初始化或更新图表
    if (chartInstance) {
      updateCharts(data)
    } else {
      initCharts(data)
    }
    
    if (showLoading) {
      ElMessage.success('数据加载成功')
    }
  } catch (error) {
    console.error('加载统计数据失败:', error)
    ElMessage.error('数据加载失败，请稍后重试')
    loading.value = false
  } finally {
    refreshing.value = false
  }
}

// 刷新数据
const refreshData = async () => {
  refreshing.value = true
  await loadStatistics(false)
  ElMessage.success('数据已刷新')
}

const initCharts = (data) => {
  // 确保 DOM 元素存在
  if (!chartRef2.value) {
    console.error('图表容器未找到')
    return
  }
  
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
  
  try {
    // 图表配置
    chartInstance = echarts.init(chartRef2.value)
    chartInstance.setOption({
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
      if (chartInstance) {
        chartInstance.resize()
      }
    })
  } catch (error) {
    console.error('图表初始化失败:', error)
  }
}

// 更新图表数据
const updateCharts = (data) => {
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
  
  if (chartInstance) {
    chartInstance.setOption({
      series: [{
        data: [
          year3Data.case,
          year3Data.filing,
          year3Data.execution,
          year3Data.judgment
        ]
      }]
    })
  }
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
  animation: fadeInUp 0.5s ease-out forwards;
  opacity: 0;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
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
