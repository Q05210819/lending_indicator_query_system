<template>
  <div class="company-map">
    <el-card>
      <template #header>
        <div class="map-header">
          <span>企业地图分布</span>
          <div class="map-controls">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索企业"
              style="width: 200px; margin-right: 10px;"
              clearable
              @clear="handleSearch"
            >
              <template #append>
                <el-button icon="Search" @click="handleSearch" />
              </template>
            </el-input>
            <el-select
              v-model="selectedCity"
              placeholder="选择城市"
              style="width: 150px; margin-right: 10px;"
              clearable
              @change="handleCityChange"
            >
              <el-option label="全部" value="" />
              <el-option label="重庆市" value="重庆市" />
            </el-select>
            <el-tag>企业总数: {{ totalCompanies }}</el-tag>
          </div>
        </div>
      </template>
      
      <div class="map-wrapper">
        <div id="map-container" v-loading="loading"></div>
        
        <!-- 企业列表侧边栏 -->
        <div class="company-sidebar" v-if="selectedCompany">
          <div class="sidebar-header">
            <span>企业详情</span>
            <el-button 
              type="text" 
              icon="Close" 
              @click="selectedCompany = null"
            />
          </div>
          <div class="sidebar-content">
            <h3>{{ selectedCompany.name }}</h3>
            <el-descriptions :column="1" size="small" border>
              <el-descriptions-item label="社会信用代码">
                {{ selectedCompany.credit_code }}
              </el-descriptions-item>
              <el-descriptions-item label="法人代表">
                {{ selectedCompany.legal_person }}
              </el-descriptions-item>
              <el-descriptions-item label="企业类型">
                {{ selectedCompany.firm_type }}
              </el-descriptions-item>
              <el-descriptions-item label="注册资本">
                {{ selectedCompany.registered_capital }}万元
              </el-descriptions-item>
              <el-descriptions-item label="成立日期">
                {{ selectedCompany.establishment_date }}
              </el-descriptions-item>
              <el-descriptions-item label="状态">
                <el-tag :type="selectedCompany.status === '在营' ? 'success' : 'danger'">
                  {{ selectedCompany.status }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="地址">
                {{ selectedCompany.address }}
              </el-descriptions-item>
            </el-descriptions>
            <div class="sidebar-actions">
              <el-button type="primary" @click="viewDetail">查看详情</el-button>
              <el-button @click="assessRisk">风险评估</el-button>
            </div>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import AMapLoader from '@amap/amap-jsapi-loader'
import { getCompanyList } from '@/api/company'

const router = useRouter()
const loading = ref(true)
const searchKeyword = ref('')
const selectedCity = ref('')
const totalCompanies = ref(0)
const selectedCompany = ref(null)
const companies = ref([])
const map = ref(null)
const markers = ref([])

// 初始化地图
const initMap = async () => {
  try {
    window._AMapSecurityConfig = {
      securityJsCode: 'a826f6e1f6c272f6938f5c001ecd6180'
    }

    const AMap = await AMapLoader.load({
      key: 'b2ed716044c9b994b91ce013d99612cc',
      version: '2.0',
      plugins: ['AMap.Marker', 'AMap.InfoWindow', 'AMap.ToolBar', 'AMap.Scale']
    })

    // 创建地图实例
    map.value = new AMap.Map('map-container', {
      zoom: 11,
      center: [106.5, 29.6], // 重庆市中心
      viewMode: '2D',
      mapStyle: 'amap://styles/normal'
    })

    // 添加工具条
    map.value.addControl(new AMap.ToolBar())
    map.value.addControl(new AMap.Scale())

    // 加载企业数据
    await loadCompanies()
  } catch (error) {
    console.error('地图加载失败:', error)
    ElMessage.error('地图加载失败，请刷新页面重试')
  } finally {
    loading.value = false
  }
}

// 加载企业数据
const loadCompanies = async () => {
  try {
    const params = {
      page_size: 1000, // 加载前1000个企业
      search: searchKeyword.value,
      city: selectedCity.value
    }
    
    const res = await getCompanyList(params)
    companies.value = res.results
    totalCompanies.value = res.count
    
    // 清除旧标记
    clearMarkers()
    
    // 添加企业标记
    addMarkers(companies.value)
    
    // 自动调整视野
    if (companies.value.length > 0) {
      fitView()
    }
  } catch (error) {
    console.error('加载企业数据失败:', error)
    ElMessage.error('加载企业数据失败')
  }
}

// 添加标记点
const addMarkers = (companyList) => {
  if (!map.value) return

  companyList.forEach(company => {
    // 检查是否有坐标
    if (!company.gd_longitude || !company.gd_latitude) {
      return
    }

    const position = [
      parseFloat(company.gd_longitude),
      parseFloat(company.gd_latitude)
    ]

    // 创建标记
    const marker = new AMap.Marker({
      position: position,
      title: company.name,
      icon: new AMap.Icon({
        size: new AMap.Size(25, 34),
        image: getMarkerIcon(company.status),
        imageSize: new AMap.Size(25, 34)
      })
    })

    // 点击标记显示信息
    marker.on('click', () => {
      selectedCompany.value = company
      map.value.setCenter(position)
    })

    // 添加到地图
    marker.setMap(map.value)
    markers.value.push(marker)
  })
}

// 获取标记图标
const getMarkerIcon = (status) => {
  // 在营企业用绿色，注销企业用红色
  if (status === '在营') {
    return '//a.amap.com/jsapi_demos/static/demo-center/icons/poi-marker-default.png'
  } else {
    return '//a.amap.com/jsapi_demos/static/demo-center/icons/poi-marker-red.png'
  }
}

// 清除所有标记
const clearMarkers = () => {
  markers.value.forEach(marker => {
    marker.setMap(null)
  })
  markers.value = []
}

// 自动调整视野
const fitView = () => {
  if (!map.value || markers.value.length === 0) return
  map.value.setFitView(markers.value)
}

// 搜索企业
const handleSearch = () => {
  loadCompanies()
}

// 城市切换
const handleCityChange = () => {
  loadCompanies()
}

// 查看详情
const viewDetail = () => {
  if (selectedCompany.value) {
    router.push(`/companies/${selectedCompany.value.id}`)
  }
}

// 风险评估
const assessRisk = () => {
  if (selectedCompany.value) {
    router.push({
      path: '/risk-assessment',
      query: { companyId: selectedCompany.value.id }
    })
  }
}

onMounted(() => {
  initMap()
})

onUnmounted(() => {
  // 销毁地图
  if (map.value) {
    map.value.destroy()
  }
})
</script>

<style scoped>
.company-map {
  padding: 20px;
}

.map-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.map-controls {
  display: flex;
  align-items: center;
}

.map-wrapper {
  position: relative;
  height: 600px;
}

#map-container {
  width: 100%;
  height: 100%;
}

.company-sidebar {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 350px;
  background: white;
  border-radius: 4px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
  max-height: 580px;
  overflow-y: auto;
}

.sidebar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  border-bottom: 1px solid #eee;
  font-weight: bold;
}

.sidebar-content {
  padding: 15px;
}

.sidebar-content h3 {
  margin: 0 0 15px 0;
  font-size: 16px;
  color: #333;
}

.sidebar-actions {
  margin-top: 15px;
  display: flex;
  gap: 10px;
}

.sidebar-actions .el-button {
  flex: 1;
}
</style>
