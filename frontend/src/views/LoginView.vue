<template>
  <div class="login-body">
    <div class="login-container">
      <div class="login-header">
        <h2>老旧小区微更新</h2>
        <p>管理系统登录</p>
      </div>

      <div v-if="errorMsg" class="alert alert-danger" role="alert">
        {{ errorMsg }}
      </div>

      <form @submit.prevent="handleLogin">
        <div class="login-type-selector">
          <div
            class="login-type-btn"
            :class="{ active: loginType === 'user' }"
            @click="loginType = 'user'"
          >
            <i class="bi bi-person"></i>
            <span>用户登录</span>
          </div>
          <div
            class="login-type-btn"
            :class="{ active: loginType === 'admin' }"
            @click="loginType = 'admin'"
          >
            <i class="bi bi-shield-lock"></i>
            <span>管理员登录</span>
          </div>
        </div>

        <div class="mb-3">
          <label class="form-label">用户名</label>
          <input
            type="text"
            class="form-control"
            v-model="form.username"
            required
            placeholder="请输入用户名"
          />
        </div>

        <div class="mb-3">
          <label class="form-label">密码</label>
          <input
            type="password"
            class="form-control"
            v-model="form.password"
            required
            placeholder="请输入密码"
          />
        </div>

        <div class="form-check mb-3">
          <input class="form-check-input" type="checkbox" v-model="form.rememberMe" id="rememberMe" />
          <label class="form-check-label" for="rememberMe" style="color: #495057; font-size: 14px;">
            7天免登录
          </label>
        </div>

        <button type="submit" class="btn-login" :disabled="loading">
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          <i class="bi bi-box-arrow-in-right"></i> 登录
        </button>

        <div v-if="loginType !== 'admin'" style="text-align: center; margin-top: 20px;">
          <span style="color: #6c757d;">还没有账号？</span>
          <a href="#" @click.prevent="$router.push('/register')" style="color: #667eea; text-decoration: none; font-weight: 600;">立即注册</a>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores'
import { ElMessage } from 'element-plus'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)
const loginType = ref('user')
const errorMsg = ref('')

const form = reactive({ username: '', password: '', rememberMe: false })

async function handleLogin() {
  if (!form.username.trim() || !form.password.trim()) {
    ElMessage.warning('请输入用户名和密码')
    return
  }
  loading.value = true
  errorMsg.value = ''
  try {
    await auth.login({ username: form.username, password: form.password })
    router.push('/admin')
  } catch (e: any) {
    errorMsg.value = e?.response?.data?.detail || e?.message || '登录失败，请检查用户名和密码'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-body {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
.login-container {
  background: white;
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  padding: 50px;
  width: 100%;
  max-width: 450px;
  animation: slideUp 0.5s ease;
}
@keyframes slideUp {
  from { opacity: 0; transform: translateY(30px); }
  to { opacity: 1; transform: translateY(0); }
}
.login-header {
  text-align: center;
  margin-bottom: 40px;
}
.login-header h2 {
  color: #1a1a2e;
  font-weight: 700;
  margin-bottom: 10px;
}
.login-header p {
  color: #6c757d;
  font-size: 14px;
}
.login-type-selector {
  display: flex;
  gap: 15px;
  margin-bottom: 30px;
}
.login-type-btn {
  flex: 1;
  padding: 15px;
  border: 2px solid #e9ecef;
  border-radius: 12px;
  background: white;
  cursor: pointer;
  transition: all 0.3s;
  text-align: center;
}
.login-type-btn:hover {
  border-color: #667eea;
  transform: translateY(-2px);
}
.login-type-btn.active {
  border-color: #667eea;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
}
.login-type-btn i {
  font-size: 32px;
  display: block;
  margin-bottom: 8px;
  color: #667eea;
}
.login-type-btn span {
  font-weight: 600;
  color: #1a1a2e;
  font-size: 14px;
}
.form-control {
  border: 2px solid #e9ecef;
  border-radius: 10px;
  padding: 12px 16px;
  font-size: 15px;
  transition: all 0.3s;
}
.form-control:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}
.form-label {
  font-weight: 600;
  color: #1a1a2e;
  margin-bottom: 8px;
}
.btn-login {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 10px;
  color: white;
  font-weight: 600;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s;
  margin-top: 20px;
}
.btn-login:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
}
.alert {
  border-radius: 10px;
  border: none;
}
</style>
