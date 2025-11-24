<template>
  <div class="statistics-screen" v-loading="loading" element-loading-text="正在加载数据...">
    <!-- 主要内容区域 -->
    <div class="screen-content" v-show="!loading">
      <!-- 第一行：服务内容和企业立案情况 -->
      <el-row :gutter="20" class="screen-row">
        <!-- 左侧：服务内容 -->
        <el-col :span="8">
          <div class="screen-card">
            <div class="card-header">
              <span class="card-number">01</span>
              <span class="card-title">服务内容</span>
            </div>
            <div class="service-grid">
              <div v-for="item in serviceItems" :key="item.name" class="service-item">
                <el-icon :size="32" class="service-icon">
                  <component :is="item.icon" />
                </el-icon>
                <span class="service-name">{{ item.name }}</span>
              </div>
            </div>
          </div>
        </el-col>

        <!-- 中间：涉案金额情况（滚动表格） -->
        <el-col :span="8">
          <div class="screen-card">
            <div class="card-header">
              <span class="card-number">02</span>
              <span class="card-title">涉案金额情况</span>
            </div>
            <div class="scroll-table-container">
              <table class="scroll-table">
                <thead>
                  <tr>
                    <th>公司名称</th>
                    <th>法人</th>
                    <th>近1年</th>
                    <th>近2年</th>
                    <th>近3年</th>
                  </tr>
                </thead>
                <tbody ref="scrollTableBody">
                  <tr v-for="(item, index) in displayCompanies" :key="index">
                    <td class="company-name">{{ item.name }}</td>
                    <td>{{ item.f_ren }}</td>
                    <td class="amount-cell">{{ formatAmount(item.li_an_1) }}</td>
                    <td class="amount-cell">{{ formatAmount(item.li_an_2) }}</td>
                    <td class="amount-cell">{{ formatAmount(item.li_an_3) }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </el-col>

        <!-- 右侧：企业立案情况 -->
        <el-col :span="8">
          <div class="screen-card">
            <div class="card-header">
              <span class="card-number">03</span>
              <span class="card-title">企业立案情况</span>
            </div>
            <div class="stats-numbers">
              <div class="stat-item">
                <div class="stat-value">{{ formatNumber(stats.total_companies) }}</div>
                <div class="stat-label">近年立案</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ formatNumber(stats.credit_companies) }}</div>
                <div class="stat-label">近年集团</div>
              </div>
            </div>
          </div>
        </el-col>
      </el-row>

      <!-- 第二行：企业类型分布和立案趋势 -->
      <el-row :gutter="20" class="screen-row">
        <!-- 左侧：企业类型分布 -->
        <el-col :span="12">
          <div class="screen-card">
            <div class="card-header">
              <span class="card-number">04</span>
              <span class="card-title">企业类型与立案情况</span>
            </div>
            <div ref="pieChartRef" style="height: 320px;"></div>
          </div>
        </el-col>

        <!-- 右侧：立案趋势 -->
        <el-col :span="12">
          <div class="screen-card">
            <div class="card-header">
              <span class="card-number">05</span>
              <span class="card-title">立案趋势分析</span>
            </div>
            <div ref="lineChartRef" style="height: 320px;"></div>
          </div>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { 
  OfficeBuilding, 
  ShoppingCart, 
  Monitor, 
  Location, 
  Connection,
  Food,
  User,
  TrendCharts,
  MoreFilled
} from '@element-plus/icons-vue'
import { getStatistics } from '@/api/company'
import request from '@/api/request'

const stats = ref({
  total_companies: 0,
  credit_companies: 0,
  execution_companies: 0
})

const serviceItems = ref([
  { name: '机械制造', icon: OfficeBuilding },
  { name: '物流运输', icon: ShoppingCart },
  { name: '食品加工', icon: Food },
  { name: '装饰', icon: Monitor },
  { name: '互联网', icon: Connection },
  { name: '餐饮行业', icon: Food },
  { name: '财务', icon: User },
  { name: '销售与客户', icon: TrendCharts },
  { name: '其他服务', icon: MoreFilled }
])

const companiesData = ref([])
const displayCompanies = ref([])
const scrollTableBody = ref(null)
let scrollInterval = null

const pieChartRef = ref(null)
const lineChartRef = ref(null)

// 格式化数字
const formatNumber = (num) => {
  if (!num) return '0'
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万'
  }
  return num.toString()
}

// 格式化金额
const formatAmount = (amount) => {
  if (!amount || amount === 0) return '0'
  return amount.toLocaleString()
}

const loading = ref(true)

// 加载统计数据（优化版）
const loadStatistics = async () => {
  loading.value = true
  
  try {
    // 并行加载数据，提升速度
    const [statsData, companiesResponse] = await Promise.all([
      getStatistics(),
      request.get('/companies/rating_basis/')
    ])
    
    stats.value = statsData
    companiesData.value = companiesResponse.data || companiesResponse
    
    // 初始化显示数据
    displayCompanies.value = [...companiesData.value.slice(0, 8)]
    
    // 等待 DOM 更新后再初始化图表
    loading.value = false
    
    // 使用 nextTick 确保 DOM 已渲染
    await nextTick()
    await new Promise(resolve => setTimeout(resolve, 100))
    
    // 初始化图表
    initCharts(statsData)
    
    // 启动滚动
    startScroll()
  } catch (error) {
    console.error('加载统计数据失败:', error)
    loading.value = false
  }
}

// 启动滚动效果
const startScroll = () => {
  if (companiesData.value.length <= 8) {
    return // 数据不足，不需要滚动
  }
  
  let currentIndex = 0
  scrollInterval = setInterval(() => {
    currentIndex = (currentIndex + 1) % companiesData.value.length
    const endIndex = currentIndex + 8
    if (endIndex <= companiesData.value.length) {
      displayCompanies.value = companiesData.value.slice(currentIndex, endIndex)
    } else {
      displayCompanies.value = [
        ...companiesData.value.slice(currentIndex),
        ...companiesData.value.slice(0, endIndex - companiesData.value.length)
      ]
    }
  }, 2500) // 每2.5秒滚动一次
}

// 初始化图表
const initCharts = (data) => {
  // 确保 DOM 已经渲染
  if (!pieChartRef.value || !lineChartRef.value) {
    console.error('图表容器未找到')
    return
  }
  
  // 饼图 - 企业类型分布
  const pieChart = echarts.init(pieChartRef.value)
  pieChart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: '10%',
      top: 'center',
      textStyle: {
        color: '#666',
        fontSize: 12
      }
    },
    series: [
      {
        name: '企业类型',
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['35%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 8,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          }
        },
        data: [
          { value: data.credit_companies || 0, name: '有立案记录', itemStyle: { color: '#FF6B6B' } },
          { value: data.execution_companies || 0, name: '有执行记录', itemStyle: { color: '#4ECDC4' } },
          { value: (data.total_companies - data.credit_companies - data.execution_companies) || 0, name: '正常企业', itemStyle: { color: '#95E1D3' } }
        ]
      }
    ]
  })

  // 折线图 - 立案趋势
  const lineChart = echarts.init(lineChartRef.value)
  lineChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: ['涉案次数', '立案次数', '执行次数', '裁判次数'],
      top: 10,
      textStyle: {
        color: '#666',
        fontSize: 12
      }
    },
    grid: {
      left: '8%',
      right: '8%',
      top: '20%',
      bottom: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['近1年', '近2年', '近3年'],
      axisLine: {
        lineStyle: { color: '#ddd' }
      },
      axisLabel: {
        color: '#666'
      }
    },
    yAxis: {
      type: 'value',
      axisLine: {
        lineStyle: { color: '#ddd' }
      },
      axisLabel: {
        color: '#666',
        formatter: (value) => {
          if (value >= 10000) {
            return (value / 10000).toFixed(0) + '万'
          }
          return value
        }
      },
      splitLine: {
        lineStyle: { color: '#f0f0f0' }
      }
    },
    series: [
      {
        name: '涉案次数',
        type: 'line',
        smooth: true,
        data: [data.total_case_1y || 0, data.total_case_2y || 0, data.total_case_3y || 0],
        itemStyle: { color: '#FF6B6B' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(255, 107, 107, 0.3)' },
              { offset: 1, color: 'rgba(255, 107, 107, 0.05)' }
            ]
          }
        }
      },
      {
        name: '立案次数',
        type: 'line',
        smooth: true,
        data: [data.total_filing_1y || 0, data.total_filing_2y || 0, data.total_filing_3y || 0],
        itemStyle: { color: '#4ECDC4' }
      },
      {
        name: '执行次数',
        type: 'line',
        smooth: true,
        data: [data.total_execution_1y || 0, data.total_execution_2y || 0, data.total_execution_3y || 0],
        itemStyle: { color: '#95E1D3' }
      },
      {
        name: '裁判次数',
        type: 'line',
        smooth: true,
        data: [data.total_judgment_1y || 0, data.total_judgment_2y || 0, data.total_judgment_3y || 0],
        itemStyle: { color: '#FFE66D' }
      }
    ]
  })

  // 响应式调整
  window.addEventListener('resize', () => {
    pieChart.resize()
    lineChart.resize()
  })
}

onMounted(() => {
  loadStatistics()
})

onUnmounted(() => {
  if (scrollInterval) {
    clearInterval(scrollInterval)
  }
})
</script>

<style scoped>
.statistics-screen {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e8eef5 100%);
  padding: 20px;
}

.screen-header {
  text-align: center;
  margin-bottom: 30px;
}

.screen-title {
  font-size: 32px;
  font-weight: bold;
  color: #2c3e50;
  margin: 0;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.1);
}

.screen-content {
  max-width: 1600px;
  margin: 0 auto;
}

.screen-row {
  margin-bottom: 20px;
}

.screen-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  height: 100%;
  transition: all 0.3s;
}

.screen-card:hover {
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 2px solid #f0f0f0;
}

.card-number {
  display: inline-block;
  width: 40px;
  height: 40px;
  line-height: 40px;
  text-align: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 8px;
  font-size: 18px;
  font-weight: bold;
  margin-right: 12px;
}

.card-title {
  font-size: 18px;
  font-weight: bold;
  color: #2c3e50;
}

/* 服务内容网格 */
.service-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
}

.service-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: all 0.3s;
  cursor: pointer;
}

.service-item:hover {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  transform: scale(1.05);
}

.service-icon {
  margin-bottom: 8px;
  color: #667eea;
}

.service-item:hover .service-icon {
  color: white;
}

.service-name {
  font-size: 13px;
  font-weight: 500;
}

/* 滚动表格 */
.scroll-table-container {
  height: 320px;
  overflow: hidden;
  position: relative;
}

.scroll-table {
  width: 100%;
  border-collapse: collapse;
}

.scroll-table thead {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  position: sticky;
  top: 0;
  z-index: 10;
}

.scroll-table th {
  padding: 12px 8px;
  font-size: 13px;
  font-weight: 600;
  text-align: left;
}

.scroll-table tbody {
  display: block;
  height: 280px;
  overflow: hidden;
}

.scroll-table thead,
.scroll-table tbody tr {
  display: table;
  width: 100%;
  table-layout: fixed;
}

.scroll-table tbody tr {
  border-bottom: 1px solid #f0f0f0;
  transition: all 0.3s;
  animation: fadeIn 0.5s ease-in-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.scroll-table tbody tr:hover {
  background: #f8f9fa;
  transform: scale(1.02);
}

.scroll-table td {
  padding: 10px 8px;
  font-size: 12px;
  color: #666;
}

.company-name {
  font-weight: 500;
  color: #2c3e50;
  max-width: 150px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.amount-cell {
  font-weight: 600;
  color: #FF6B6B;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
}

/* 统计数字 */
.stats-numbers {
  display: flex;
  justify-content: space-around;
  align-items: center;
  height: 320px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 48px;
  font-weight: bold;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 10px;
}

.stat-label {
  font-size: 16px;
  color: #666;
  font-weight: 500;
}
</style>
