<template>
  <div class="permission-management">
    <el-card>
      <template #header>
        <span class="card-title">权限配置说明</span>
      </template>

      <el-row :gutter="20">
        <!-- 管理员权限 -->
        <el-col :span="12">
          <div class="permission-card admin-card">
            <div class="permission-header">
              <el-icon :size="32" color="#F56C6C"><Key /></el-icon>
              <h3>管理员权限</h3>
            </div>
            <el-divider />
            <div class="permission-content">
              <h4>权限范围</h4>
              <ul class="permission-list">
                <li>
                  <el-icon color="#67C23A"><CircleCheck /></el-icon>
                  <span>系统管理：用户管理、权限配置、数据导入、日志审计</span>
                </li>
                <li>
                  <el-icon color="#67C23A"><CircleCheck /></el-icon>
                  <span>全功能访问：可操作所有菜单和功能模块</span>
                </li>
              </ul>

              <h4>核心功能</h4>
              <ul class="permission-list">
                <li>
                  <el-icon color="#409EFF"><Operation /></el-icon>
                  <span><strong>用户管理：</strong>创建/删除用户，调整用户状态（启用/禁用），批量管理用户组权限</span>
                </li>
                <li>
                  <el-icon color="#409EFF"><Operation /></el-icon>
                  <span><strong>权限配置：</strong>定义菜单权限，按用户组分配功能模块</span>
                </li>
                <li>
                  <el-icon color="#409EFF"><Operation /></el-icon>
                  <span><strong>数据维护：</strong>审核企业数据准确性，批量导入/更新基础信息</span>
                </li>
                <li>
                  <el-icon color="#409EFF"><Operation /></el-icon>
                  <span><strong>日志审计：</strong>查看系统操作日志，监控用户行为</span>
                </li>
              </ul>

              <h4>可访问菜单</h4>
              <div class="menu-tags">
                <el-tag type="danger" v-for="menu in adminMenus" :key="menu">{{ menu }}</el-tag>
              </div>
            </div>
          </div>
        </el-col>

        <!-- 普通用户权限 -->
        <el-col :span="12">
          <div class="permission-card user-card">
            <div class="permission-header">
              <el-icon :size="32" color="#409EFF"><User /></el-icon>
              <h3>普通用户权限</h3>
            </div>
            <el-divider />
            <div class="permission-content">
              <h4>权限范围</h4>
              <ul class="permission-list">
                <li>
                  <el-icon color="#E6A23C"><Warning /></el-icon>
                  <span>受限访问：仅能操作被分配的菜单</span>
                </li>
                <li>
                  <el-icon color="#E6A23C"><Warning /></el-icon>
                  <span>数据只读：可查询企业信息，但无法修改基础数据或权限配置</span>
                </li>
              </ul>

              <h4>核心功能</h4>
              <ul class="permission-list">
                <li>
                  <el-icon color="#409EFF"><Search /></el-icon>
                  <span><strong>信息查询：</strong>通过多条件筛选企业，查看详情页及风险指标</span>
                </li>
                <li>
                  <el-icon color="#409EFF"><Search /></el-icon>
                  <span><strong>风险评估：</strong>输入企业名称生成风险报告，获取放贷建议</span>
                </li>
                <li>
                  <el-icon color="#409EFF"><Search /></el-icon>
                  <span><strong>可视化分析：</strong>查看统计报表与地图分布，辅助决策</span>
                </li>
                <li>
                  <el-icon color="#409EFF"><Search /></el-icon>
                  <span><strong>报告查看：</strong>查看和导出风险评估报告</span>
                </li>
              </ul>

              <h4>可访问菜单</h4>
              <div class="menu-tags">
                <el-tag type="primary" v-for="menu in userMenus" :key="menu">{{ menu }}</el-tag>
              </div>

              <h4>限制说明</h4>
              <ul class="permission-list restriction">
                <li>
                  <el-icon color="#F56C6C"><CircleClose /></el-icon>
                  <span>无法访问系统管理相关功能</span>
                </li>
                <li>
                  <el-icon color="#F56C6C"><CircleClose /></el-icon>
                  <span>无法修改或删除企业基础数据</span>
                </li>
                <li>
                  <el-icon color="#F56C6C"><CircleClose /></el-icon>
                  <span>无法管理其他用户账户</span>
                </li>
              </ul>
            </div>
          </div>
        </el-col>
      </el-row>
    </el-card>

    <!-- 权限对比表 -->
    <el-card style="margin-top: 20px;">
      <template #header>
        <span class="card-title">权限对比表</span>
      </template>

      <el-table :data="permissionComparison" border stripe>
        <el-table-column prop="feature" label="功能模块" width="200" />
        <el-table-column label="管理员" width="150" align="center">
          <template #default="{ row }">
            <el-icon v-if="row.admin" color="#67C23A" :size="20"><CircleCheck /></el-icon>
            <el-icon v-else color="#F56C6C" :size="20"><CircleClose /></el-icon>
          </template>
        </el-table-column>
        <el-table-column label="普通用户" width="150" align="center">
          <template #default="{ row }">
            <el-icon v-if="row.user" color="#67C23A" :size="20"><CircleCheck /></el-icon>
            <el-icon v-else color="#F56C6C" :size="20"><CircleClose /></el-icon>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="说明" min-width="300" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { 
  Key, 
  User, 
  CircleCheck, 
  CircleClose, 
  Warning, 
  Operation,
  Search
} from '@element-plus/icons-vue'

const adminMenus = ref([
  '首页',
  '企业信息查询',
  '风险评估',
  '风险报告',
  '统计报表',
  '企业地图',
  '用户管理',
  '权限管理',
  '数据导入'
])

const userMenus = ref([
  '首页',
  '企业信息查询',
  '风险评估',
  '风险报告',
  '统计报表',
  '企业地图'
])

const permissionComparison = ref([
  {
    feature: '首页',
    admin: true,
    user: true,
    description: '查看系统概览和统计数据'
  },
  {
    feature: '企业信息查询',
    admin: true,
    user: true,
    description: '查询和浏览企业基本信息'
  },
  {
    feature: '企业数据编辑',
    admin: true,
    user: false,
    description: '修改、删除企业基础数据'
  },
  {
    feature: '风险评估',
    admin: true,
    user: true,
    description: '对企业进行风险评估分析'
  },
  {
    feature: '风险报告',
    admin: true,
    user: true,
    description: '查看和导出风险评估报告'
  },
  {
    feature: '统计报表',
    admin: true,
    user: true,
    description: '查看数据统计和可视化大屏'
  },
  {
    feature: '企业地图',
    admin: true,
    user: true,
    description: '查看企业地理位置分布'
  },
  {
    feature: '用户管理',
    admin: true,
    user: false,
    description: '创建、编辑、删除用户账户'
  },
  {
    feature: '权限管理',
    admin: true,
    user: false,
    description: '配置用户权限和角色'
  },
  {
    feature: '数据导入',
    admin: true,
    user: false,
    description: '批量导入企业数据'
  },
  {
    feature: '系统日志',
    admin: true,
    user: false,
    description: '查看系统操作日志'
  }
])
</script>

<style scoped>
.permission-management {
  padding: 20px;
}

.card-title {
  font-size: 16px;
  font-weight: bold;
}

.permission-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  height: 100%;
}

.admin-card {
  border-left: 4px solid #F56C6C;
}

.user-card {
  border-left: 4px solid #409EFF;
}

.permission-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 10px;
}

.permission-header h3 {
  margin: 0;
  font-size: 20px;
  color: #333;
}

.permission-content h4 {
  margin: 20px 0 10px 0;
  font-size: 15px;
  color: #666;
  font-weight: 600;
}

.permission-list {
  list-style: none;
  padding: 0;
  margin: 0 0 15px 0;
}

.permission-list li {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 8px 0;
  line-height: 1.6;
}

.permission-list li span {
  flex: 1;
  color: #666;
  font-size: 14px;
}

.permission-list.restriction li span {
  color: #999;
}

.menu-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 15px;
}

.menu-tags .el-tag {
  font-size: 12px;
}
</style>
