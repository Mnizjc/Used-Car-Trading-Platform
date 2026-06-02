<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-header">
        <h2 class="auth-title">{{ mode === "login" ? "欢迎回来" : mode === "register-user" ? "创建用户账号" : "创建商家账号" }}</h2>
        <p class="auth-subtitle">{{ mode === "login" ? "登录后即可开始二手车交易" : mode === "register-user" ? "注册后将自动登录（普通用户）" : "注册后将自动登录（商家账号）" }}</p>
      </div>

      <div class="auth-tabs">
        <button type="button" class="auth-tab" :class="{ active: mode === 'login' }" :disabled="mode==='login'" @click="setMode('login')">登录</button>
        <button type="button" class="auth-tab" :class="{ active: mode === 'register-user' }" :disabled="mode==='register-user'" @click="setMode('register-user')">用户注册</button>
        <button type="button" class="auth-tab" :class="{ active: mode === 'register-merchant' }" :disabled="mode==='register-merchant'" @click="setMode('register-merchant')">商家注册</button>
      </div>

      <form @submit.prevent="onSubmit" class="auth-form">
        <label class="auth-label">
          账号
          <input v-model="form.username" class="auth-input" placeholder="请输入账号" />
        </label>
        <label class="auth-label">
          密码
          <div class="password-wrap">
            <input v-model="form.password" :type="showPassword ? 'text' : 'password'" class="auth-input" placeholder="请输入密码" />
            <button
              type="button"
              class="toggle-password"
              :title="showPassword ? '隐藏密码' : '显示密码'"
              :aria-label="showPassword ? '隐藏密码' : '显示密码'"
              @click="showPassword = !showPassword"
            >
              <span class="eye-icon">{{ showPassword ? "🙈" : "👁️" }}</span>
            </button>
          </div>
        </label>
        <label v-if="mode!=='login'" class="auth-label">
          确认密码
          <div class="password-wrap">
            <input v-model="form.confirmPassword" :type="showConfirmPassword ? 'text' : 'password'" class="auth-input" placeholder="请再次输入密码" />
            <button
              type="button"
              class="toggle-password"
              :title="showConfirmPassword ? '隐藏密码' : '显示密码'"
              :aria-label="showConfirmPassword ? '隐藏密码' : '显示密码'"
              @click="showConfirmPassword = !showConfirmPassword"
            >
              <span class="eye-icon">{{ showConfirmPassword ? "🙈" : "👁️" }}</span>
            </button>
          </div>
        </label>
        <button type="submit" class="auth-submit">{{ mode === "login" ? "登录" : "注册并登录" }}</button>
        <div v-if="error" class="auth-error">{{ error }}</div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { login as apiLogin, register as apiRegister } from "../api";

const router = useRouter();
const mode = ref("login");
const form = reactive({ username: "", password: "", confirmPassword: "" });
const error = ref("");
const showPassword = ref(false);
const showConfirmPassword = ref(false);

function setMode(nextMode) {
  mode.value = nextMode;
  error.value = "";
  showPassword.value = false;
  showConfirmPassword.value = false;
}

async function onSubmit() {
  error.value = "";
  try {
    if (mode.value !== "login") {
      if (!form.username.trim() || !form.password) {
        error.value = "请输入账号和密码";
        return;
      }
      if (form.password !== form.confirmPassword) {
        error.value = "两次输入的密码不一致";
        return;
      }
      const role = mode.value === "register-merchant" ? "MERCHANT" : "USER";
      await apiRegister({ username: form.username, password: form.password, role });
    }
    await apiLogin(form);
    router.push("/");
    // 通知 App 重新拉取用户信息
    window.dispatchEvent(new Event("auth-updated"));
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "登录失败";
  }
}
</script>

<style scoped>
.auth-page {
  min-height: calc(100vh - 130px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px 16px;
  background: radial-gradient(circle at top right, #dbeafe 0%, #f8fafc 45%, #f8fafc 100%);
}

.auth-card {
  width: 100%;
  max-width: 430px;
  border-radius: 18px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  box-shadow: 0 18px 35px rgba(15, 23, 42, 0.08);
  padding: 22px;
}

.auth-header {
  margin-bottom: 14px;
}

.auth-title {
  margin: 0;
  font-size: 26px;
  line-height: 1.2;
  color: #0f172a;
}

.auth-subtitle {
  margin: 8px 0 0;
  color: #64748b;
  font-size: 13px;
}

.auth-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 14px;
}

.auth-tab {
  flex: 1;
  height: 38px;
  border-radius: 10px;
  border: 1px solid #d1d5db;
  background: #f8fafc;
  color: #334155;
  font-weight: 700;
  cursor: pointer;
}

.auth-tab.active {
  background: linear-gradient(135deg, #2563eb, #1d4ed8);
  color: #fff;
  border-color: transparent;
}

.auth-tab:disabled {
  cursor: default;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.auth-label {
  display: block;
  font-size: 13px;
  color: #334155;
  font-weight: 700;
}

.auth-input {
  width: 100%;
  margin-top: 6px;
  border: 1px solid #cbd5e1;
  border-radius: 10px;
  padding: 10px 12px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
  background: #fff;
}

.password-wrap {
  position: relative;
}

.password-wrap .auth-input {
  padding-right: 60px;
}

.toggle-password {
  position: absolute;
  top: 50%;
  right: 8px;
  transform: translateY(-50%);
  border: 1px solid #d1d5db;
  background: #f8fafc;
  color: #334155;
  border-radius: 8px;
  font-size: 14px;
  height: 28px;
  width: 32px;
  padding: 0;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}

.eye-icon {
  line-height: 1;
}

.auth-input:focus {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
}

.auth-submit {
  margin-top: 4px;
  height: 42px;
  border: none;
  border-radius: 10px;
  background: linear-gradient(135deg, #2563eb, #1d4ed8);
  color: #fff;
  font-size: 15px;
  font-weight: 800;
  cursor: pointer;
}

.auth-submit:hover {
  filter: brightness(1.03);
}

.auth-error {
  color: #b91c1c;
  font-size: 13px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 8px;
  padding: 8px 10px;
}
</style>

