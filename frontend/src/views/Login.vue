<template>
  <div class="login-container">
    <div class="animated-bg-mesh"></div>
    <div class="login-glass-card glass-panel">
      
      <div class="login-brand">
        <div class="logo-section">
          <div class="logo-icon glow-box">
            <el-icon :size="48"><DataBoard /></el-icon>
          </div>
          <h1 class="logo-title tech-text-gradient">LMS</h1>
          <p class="logo-subtitle">实验室管理系统</p>
        </div>
        <div class="features">
          <div class="feature-item">
            <el-icon class="feature-icon"><CircleCheck /></el-icon>
            <span>智能工单管理</span>
          </div>
          <div class="feature-item">
            <el-icon class="feature-icon"><CircleCheck /></el-icon>
            <span>实时资源监控</span>
          </div>
          <div class="feature-item">
            <el-icon class="feature-icon"><CircleCheck /></el-icon>
            <span>高效协作流程</span>
          </div>
        </div>
      </div>
      
      <div class="login-form-wrapper">
        <div class="card-header">
          <h2>系统登录 <span class="pulse-dot"></span></h2>
          <p>欢迎回来，请验证您的身份</p>
        </div>
        
        <el-form :model="loginForm" :rules="rules" ref="loginFormRef" class="login-form">
          <el-form-item prop="username">
            <div class="input-wrapper">
              <el-icon class="input-icon"><User /></el-icon>
              <el-input 
                v-model="loginForm.username" 
                placeholder="请输入用户名" 
                class="tech-input"
                size="large"
              />
            </div>
          </el-form-item>
          
          <el-form-item prop="password">
            <div class="input-wrapper">
              <el-icon class="input-icon"><Lock /></el-icon>
              <el-input 
                v-model="loginForm.password" 
                type="password" 
                placeholder="请输入密码" 
                show-password 
                class="tech-input"
                size="large"
                @keyup.enter="handleLogin"
              />
            </div>
          </el-form-item>
          
          <el-form-item>
            <el-button 
              type="primary" 
              @click="handleLogin" 
              :loading="loading" 
              class="tech-login-btn"
              size="large"
            >
              <span v-if="!loading">授权登录</span>
              <span v-else>身份验证中...</span>
            </el-button>
          </el-form-item>
        </el-form>
      </div>
      
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/store/auth'

const router = useRouter()
const authStore = useAuthStore()

const loginFormRef = ref(null)
const loading = ref(false)

const loginForm = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await authStore.login(loginForm)
        ElMessage.success('登录成功')
        router.push('/dashboard')
      } catch (error) {
        console.error('Login failed:', error)
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped>
.login-container {
  display: flex;
  min-height: 100vh;
  background: var(--tech-bg-primary);
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

.animated-bg-mesh {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background-image: 
    linear-gradient(rgba(58, 123, 213, 0.08) 1px, transparent 1px),
    linear-gradient(90deg, rgba(58, 123, 213, 0.08) 1px, transparent 1px);
  background-size: 40px 40px;
  z-index: 0;
  transform: perspective(500px) rotateX(60deg) translateY(-100px) translateZ(-200px);
  animation: grid-move 15s linear infinite;
  opacity: 0.8;
}

@keyframes grid-move {
  0% { transform: perspective(500px) rotateX(60deg) translateY(0) translateZ(-200px); }
  100% { transform: perspective(500px) rotateX(60deg) translateY(40px) translateZ(-200px); }
}

.login-glass-card {
  position: relative;
  z-index: 1;
  display: flex;
  width: 100%;
  max-width: 900px;
  min-height: 500px;
  overflow: hidden;
  box-shadow: 0 20px 50px rgba(31,38,135,0.15), inset 0 0 0 1px rgba(255,255,255,0.8);
  border-radius: 16px;
  background: rgba(255,255,255,0.6);
}

.login-brand {
  flex: 1;
  background: rgba(255, 255, 255, 0.5);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  border-right: 1px solid rgba(58, 123, 213, 0.1);
  text-align: center;
}

.logo-section {
  margin-bottom: 40px;
}

.glow-box {
  width: 80px;
  height: 80px;
  background: rgba(58, 123, 213, 0.05);
  border: 1px solid var(--tech-accent-blue);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
  color: var(--tech-accent-blue);
  box-shadow: 0 0 15px rgba(58, 123, 213, 0.2);
}

.logo-title {
  font-size: 42px;
  font-weight: 700;
  margin: 0 0 10px;
  letter-spacing: 4px;
}

.logo-subtitle {
  font-size: 16px;
  font-weight: 400;
  margin: 0;
  color: var(--tech-text-secondary);
  letter-spacing: 2px;
}

.features {
  display: flex;
  flex-direction: column;
  gap: 16px;
  align-items: flex-start;
  max-width: 280px;
  margin: 0 auto;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 15px;
  font-weight: 500;
  color: var(--tech-text-primary);
}

.feature-icon {
  font-size: 18px;
  flex-shrink: 0;
  color: var(--tech-accent-blue);
}

.login-form-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 40px 50px;
  background: rgba(255, 255, 255, 0.9);
}

.card-header {
  margin-bottom: 32px;
}

.pulse-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  background-color: var(--tech-accent-blue);
  border-radius: 50%;
  margin-left: 8px;
  box-shadow: 0 0 10px var(--tech-accent-blue);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(58, 123, 213, 0.7); }
  70% { transform: scale(1); box-shadow: 0 0 0 10px rgba(58, 123, 213, 0); }
  100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(58, 123, 213, 0); }
}

.card-header h2 {
  margin: 0 0 12px;
  font-size: 24px;
  font-weight: 600;
  color: var(--tech-text-primary);
}

.card-header p {
  margin: 0;
  font-size: 14px;
  color: var(--tech-text-secondary);
}

.login-form {
  margin-bottom: 24px;
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  width: 100%;
}

.input-icon {
  position: absolute;
  left: 14px;
  font-size: 18px;
  color: var(--tech-accent-blue);
  z-index: 1;
}

.tech-input :deep(.el-input__wrapper) {
  padding-left: 45px;
  border-radius: 8px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  box-shadow: none;
  transition: all 0.3s ease;
  color: var(--tech-text-primary);
}

.tech-input :deep(.el-input__inner) {
  color: var(--tech-text-primary);
}

.tech-input :deep(.el-input__wrapper:hover) {
  border-color: rgba(58, 123, 213, 0.5);
}

.tech-input :deep(.el-input__wrapper.is-focus) {
  border-color: var(--tech-accent-blue);
  box-shadow: 0 0 0 2px rgba(58, 123, 213, 0.1);
  background: #fff;
}

.tech-login-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 2px;
  border-radius: 8px;
  background: linear-gradient(90deg, var(--tech-accent-blue), var(--tech-accent-cyan));
  border: none;
  box-shadow: 0 4px 15px rgba(58, 123, 213, 0.3);
  transition: all 0.3s ease;
  color: #fff;
  margin-top: 10px;
}

.tech-login-btn:hover {
  box-shadow: 0 6px 20px rgba(58, 123, 213, 0.4);
  transform: translateY(-1px);
}



@media (max-width: 768px) {
  .login-glass-card {
    flex-direction: column;
    margin: 20px;
    border-radius: 16px;
  }
  
  .login-brand {
    padding: 30px;
    border-right: none;
    border-bottom: 1px solid rgba(255,255,255,0.05);
  }
  
  .login-form-wrapper {
    padding: 30px;
  }
}
</style>
