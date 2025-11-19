<template>
  <div class="login-container">
    <div class="login-box">
      <h2 class="title">银行放贷指标查询系统</h2>
      
      <!-- 切换标签 -->
      <el-tabs v-model="activeTab" class="login-tabs">
        <el-tab-pane label="登录" name="login">
          <el-form :model="loginForm" :rules="loginRules" ref="loginFormRef" class="login-form">
            <el-form-item prop="username">
              <el-input 
                v-model="loginForm.username" 
                placeholder="用户名" 
                prefix-icon="User"
                @keyup.enter="handleLogin"
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input 
                v-model="loginForm.password" 
                type="password" 
                placeholder="密码" 
                prefix-icon="Lock"
                show-password
                @keyup.enter="handleLogin"
              />
            </el-form-item>
            <el-button 
              type="primary" 
              @click="handleLogin" 
              :loading="loading" 
              class="submit-btn"
            >
              登录
            </el-button>
          </el-form>
        </el-tab-pane>

        <el-tab-pane label="注册" name="register">
          <el-form :model="registerForm" :rules="registerRules" ref="registerFormRef" class="login-form">
            <el-form-item prop="username">
              <el-input 
                v-model="registerForm.username" 
                placeholder="用户名（3-20个字符）" 
                prefix-icon="User"
              />
            </el-form-item>
            <el-form-item prop="email">
              <el-input 
                v-model="registerForm.email" 
                placeholder="邮箱" 
                prefix-icon="Message"
              />
            </el-form-item>
            <el-form-item prop="phone">
              <el-input 
                v-model="registerForm.phone" 
                placeholder="手机号（可选）" 
                prefix-icon="Phone"
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input 
                v-model="registerForm.password" 
                type="password" 
                placeholder="密码（至少6个字符）" 
                prefix-icon="Lock"
                show-password
              />
            </el-form-item>
            <el-form-item prop="confirmPassword">
              <el-input 
                v-model="registerForm.confirmPassword" 
                type="password" 
                placeholder="确认密码" 
                prefix-icon="Lock"
                show-password
              />
            </el-form-item>
            <el-form-item prop="role">
              <el-select 
                v-model="registerForm.role" 
                placeholder="选择角色" 
                style="width: 100%;"
              >
                <template #prefix>
                  <el-icon v-if="registerForm.role === 'user'" color="#409EFF">
                    <User />
                  </el-icon>
                  <el-icon v-else-if="registerForm.role === 'admin'" color="#F56C6C">
                    <Key />
                  </el-icon>
                </template>
                <el-option 
                  label="普通用户" 
                  value="user"
                >
                  <div class="role-option">
                    <el-icon color="#409EFF"><User /></el-icon>
                    <span>普通用户</span>
                    <span class="role-desc">查询和分析功能</span>
                  </div>
                </el-option>
                <el-option 
                  label="管理员" 
                  value="admin"
                >
                  <div class="role-option">
                    <el-icon color="#F56C6C"><Key /></el-icon>
                    <span>管理员</span>
                    <span class="role-desc">完整系统权限</span>
                  </div>
                </el-option>
              </el-select>
            </el-form-item>
            <el-button 
              type="primary" 
              @click="handleRegister" 
              :loading="loading" 
              class="submit-btn"
            >
              注册
            </el-button>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Key } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import request from '@/api/request'

const router = useRouter()
const userStore = useUserStore()
const loginFormRef = ref()
const registerFormRef = ref()
const loading = ref(false)
const activeTab = ref('login')

// 登录表单
const loginForm = ref({
  username: '',
  password: ''
})

const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

// 注册表单
const registerForm = ref({
  username: '',
  email: '',
  phone: '',
  password: '',
  confirmPassword: '',
  role: 'user'
})

// 验证确认密码
const validateConfirmPassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== registerForm.value.password) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于 6 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ]
}

// 登录处理
const handleLogin = async () => {
  try {
    await loginFormRef.value.validate()
  } catch {
    return
  }
  
  loading.value = true
  try {
    await userStore.userLogin(loginForm.value)
    ElMessage.success('登录成功')
    router.push('/')
  } catch (error) {
    if (error.response) {
      const status = error.response.status
      const data = error.response.data
      
      if (status === 401) {
        ElMessage.error('用户名或密码错误')
      } else if (status === 403) {
        ElMessage.error(data.error || '账户已被禁用')
      } else if (status === 400) {
        ElMessage.error(data.error || '请求参数错误')
      } else {
        ElMessage.error('登录失败，请稍后重试')
      }
    } else {
      ElMessage.error('网络连接失败，请检查网络')
    }
  } finally {
    loading.value = false
  }
}

// 注册处理
const handleRegister = async () => {
  try {
    await registerFormRef.value.validate()
  } catch {
    return
  }
  
  loading.value = true
  try {
    const { confirmPassword, ...registerData } = registerForm.value
    await request.post('/users/register/', registerData)
    
    ElMessage.success('注册成功！请登录')
    
    // 切换到登录标签
    activeTab.value = 'login'
    
    // 清空注册表单
    registerForm.value = {
      username: '',
      email: '',
      phone: '',
      password: '',
      confirmPassword: '',
      role: 'user'
    }
    registerFormRef.value.resetFields()
    
  } catch (error) {
    if (error.response) {
      const data = error.response.data
      if (data.username) {
        ElMessage.error('用户名已存在')
      } else if (data.email) {
        ElMessage.error('邮箱已被使用')
      } else if (data.error) {
        ElMessage.error(data.error)
      } else {
        ElMessage.error('注册失败，请稍后重试')
      }
    } else {
      ElMessage.error('网络连接失败，请检查网络')
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.login-box {
  width: 450px;
  padding: 40px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
}

.title {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
  font-size: 24px;
  font-weight: bold;
}

.login-tabs {
  margin-top: 10px;
}

.login-tabs :deep(.el-tabs__header) {
  margin-bottom: 30px;
}

.login-tabs :deep(.el-tabs__item) {
  font-size: 16px;
  font-weight: 500;
}

.login-form {
  margin-top: 10px;
}

.submit-btn {
  width: 100%;
  margin-top: 10px;
  height: 42px;
  font-size: 16px;
}

.role-option {
  display: flex;
  align-items: center;
  gap: 10px;
}

.role-option span:first-of-type {
  font-weight: 500;
}

.role-desc {
  margin-left: auto;
  font-size: 12px;
  color: #999;
}

/* 表单项样式优化 */
.login-form :deep(.el-input__wrapper) {
  padding: 10px 15px;
}

.login-form :deep(.el-input__inner) {
  font-size: 14px;
}

/* 选择框样式 */
.login-form :deep(.el-select) {
  width: 100%;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .login-box {
    width: 100%;
    max-width: 400px;
    padding: 30px 20px;
  }
  
  .title {
    font-size: 20px;
  }
}
</style>
