<template>
  <div class="profile-container">
    <el-card class="profile-card">
      <template #header>
        <div class="card-header">
          <span>个人信息</span>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <!-- 基本信息 -->
        <el-tab-pane label="基本信息" name="basic">
          <el-form :model="userForm" label-width="100px" class="profile-form">
            <el-form-item label="用户名">
              <el-input v-model="userForm.username" disabled />
            </el-form-item>

            <el-form-item label="邮箱">
              <el-input v-model="userForm.email" />
            </el-form-item>

            <el-form-item label="手机号">
              <el-input v-model="userForm.phone" maxlength="11" />
            </el-form-item>

            <el-form-item label="角色">
              <el-tag :type="userForm.role === 'admin' ? 'danger' : 'primary'">
                {{ userForm.role === 'admin' ? '管理员' : '普通用户' }}
              </el-tag>
            </el-form-item>

            <el-form-item label="账户状态">
              <el-tag :type="userForm.is_active ? 'success' : 'danger'">
                {{ userForm.is_active ? '正常' : '已禁用' }}
              </el-tag>
            </el-form-item>

            <el-form-item label="注册时间">
              <span>{{ formatDate(userForm.created_at) }}</span>
            </el-form-item>

            <el-form-item label="最后登录">
              <span>{{ formatDate(userForm.updated_at) }}</span>
            </el-form-item>

            <el-form-item label="最后登录IP">
              <span>{{ userForm.last_login_ip || '未知' }}</span>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="updateProfile" :loading="saving">
                保存修改
              </el-button>
              <el-button @click="resetForm">重置</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 修改密码 -->
        <el-tab-pane label="修改密码" name="password">
          <el-form
            :model="passwordForm"
            :rules="passwordRules"
            ref="passwordFormRef"
            label-width="120px"
            class="profile-form"
          >
            <el-form-item label="当前密码" prop="old_password">
              <el-input
                v-model="passwordForm.old_password"
                type="password"
                show-password
                placeholder="请输入当前密码"
              />
            </el-form-item>

            <el-form-item label="新密码" prop="new_password">
              <el-input
                v-model="passwordForm.new_password"
                type="password"
                show-password
                placeholder="请输入新密码（至少6位）"
              />
            </el-form-item>

            <el-form-item label="确认新密码" prop="confirm_password">
              <el-input
                v-model="passwordForm.confirm_password"
                type="password"
                show-password
                placeholder="请再次输入新密码"
              />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="changePassword" :loading="changingPassword">
                修改密码
              </el-button>
              <el-button @click="resetPasswordForm">重置</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 个人资料 -->
        <el-tab-pane label="个人资料" name="profile">
          <el-form :model="profileForm" label-width="100px" class="profile-form">
            <el-form-item label="头像">
              <el-upload
                class="avatar-uploader"
                action="#"
                :show-file-list="false"
                :before-upload="beforeAvatarUpload"
                :http-request="uploadAvatar"
              >
                <img v-if="profileForm.avatar" :src="profileForm.avatar" class="avatar" />
                <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
              </el-upload>
              <div class="upload-tip">支持 jpg、png 格式，大小不超过 500KB，自动压缩为 200x200</div>
            </el-form-item>

            <el-form-item label="部门">
              <el-input v-model="profileForm.department" placeholder="请输入部门" />
            </el-form-item>

            <el-form-item label="职位">
              <el-input v-model="profileForm.position" placeholder="请输入职位" />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="saveUserProfile" :loading="savingProfile">
                保存资料
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { updateUserProfile as updateProfileApi, changeUserPassword } from '@/api/user'

const userStore = useUserStore()
const activeTab = ref('basic')
const saving = ref(false)
const changingPassword = ref(false)
const savingProfile = ref(false)

const userForm = reactive({
  username: '',
  email: '',
  phone: '',
  role: '',
  is_active: true,
  created_at: '',
  updated_at: '',
  last_login_ip: ''
})

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const profileForm = reactive({
  avatar: '',
  department: '',
  position: ''
})

const passwordFormRef = ref(null)

// 密码验证规则
const passwordRules = {
  old_password: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.new_password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '未知'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

// 加载用户信息
const loadUserInfo = () => {
  const user = userStore.user
  if (user) {
    Object.assign(userForm, {
      username: user.username,
      email: user.email || '',
      phone: user.phone || '',
      role: user.role,
      is_active: user.is_active,
      created_at: user.created_at,
      updated_at: user.updated_at,
      last_login_ip: user.last_login_ip
    })

    // 加载个人资料
    if (user.profile) {
      Object.assign(profileForm, {
        avatar: user.profile.avatar || '',
        department: user.profile.department || '',
        position: user.profile.position || ''
      })
    }
  }
}

// 更新基本信息
const updateProfile = async () => {
  saving.value = true
  try {
    await updateProfileApi({
      email: userForm.email,
      phone: userForm.phone
    })
    
    // 更新本地用户信息
    await userStore.fetchUserInfo()
    
    ElMessage.success('个人信息更新成功')
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '更新失败')
  } finally {
    saving.value = false
  }
}

// 重置表单
const resetForm = () => {
  loadUserInfo()
}

// 修改密码
const changePassword = async () => {
  if (!passwordFormRef.value) return
  
  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      changingPassword.value = true
      try {
        await changeUserPassword({
          old_password: passwordForm.old_password,
          new_password: passwordForm.new_password
        })
        
        ElMessage.success('密码修改成功，请重新登录')
        
        // 清空表单
        resetPasswordForm()
        
        // 3秒后自动登出
        setTimeout(async () => {
          await userStore.userLogout()
          window.location.href = '/login'
        }, 3000)
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '密码修改失败')
      } finally {
        changingPassword.value = false
      }
    }
  })
}

// 重置密码表单
const resetPasswordForm = () => {
  passwordForm.old_password = ''
  passwordForm.new_password = ''
  passwordForm.confirm_password = ''
  passwordFormRef.value?.clearValidate()
}

// 更新个人资料
const saveUserProfile = async () => {
  savingProfile.value = true
  try {
    await updateProfileApi({
      profile: {
        avatar: profileForm.avatar,
        department: profileForm.department,
        position: profileForm.position
      }
    })
    
    // 更新本地用户信息
    await userStore.fetchUserInfo()
    
    ElMessage.success('个人资料更新成功')
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '更新失败')
  } finally {
    savingProfile.value = false
  }
}

// 上传头像前的验证
const beforeAvatarUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt500K = file.size / 1024 < 500  // 限制为 500KB

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt500K) {
    ElMessage.error('图片大小不能超过 500KB!')
    return false
  }
  return true
}

// 压缩图片
const compressImage = (file, maxWidth = 200, maxHeight = 200, quality = 0.8) => {
  return new Promise((resolve) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      const img = new Image()
      img.onload = () => {
        const canvas = document.createElement('canvas')
        let width = img.width
        let height = img.height

        // 计算缩放比例
        if (width > height) {
          if (width > maxWidth) {
            height = (height * maxWidth) / width
            width = maxWidth
          }
        } else {
          if (height > maxHeight) {
            width = (width * maxHeight) / height
            height = maxHeight
          }
        }

        canvas.width = width
        canvas.height = height

        const ctx = canvas.getContext('2d')
        ctx.drawImage(img, 0, 0, width, height)

        // 转换为 base64
        const compressedBase64 = canvas.toDataURL('image/jpeg', quality)
        resolve(compressedBase64)
      }
      img.src = e.target.result
    }
    reader.readAsDataURL(file)
  })
}

// 上传头像
const uploadAvatar = async ({ file }) => {
  try {
    // 压缩图片
    const compressedImage = await compressImage(file, 200, 200, 0.8)
    profileForm.avatar = compressedImage
    ElMessage.success('头像上传成功')
  } catch (error) {
    ElMessage.error('头像处理失败')
  }
}

onMounted(() => {
  loadUserInfo()
})
</script>

<style scoped>
.profile-container {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.profile-card {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.card-header {
  font-size: 18px;
  font-weight: bold;
}

.profile-form {
  max-width: 600px;
  margin-top: 20px;
}

.avatar-uploader {
  display: inline-block;
}

.avatar-uploader :deep(.el-upload) {
  border: 1px dashed #d9d9d9;
  border-radius: 6px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: all 0.3s;
}

.avatar-uploader :deep(.el-upload:hover) {
  border-color: #409EFF;
}

.avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 120px;
  height: 120px;
  text-align: center;
  line-height: 120px;
}

.avatar {
  width: 120px;
  height: 120px;
  display: block;
  object-fit: cover;
}

.upload-tip {
  font-size: 12px;
  color: #999;
  margin-top: 8px;
}
</style>
