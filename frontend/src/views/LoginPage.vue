<template>
  <div class="login-page">
    <div class="container">
      <div class="row justify-content-center align-items-center min-vh-100">
        <div class="col-md-5">
          <div class="card shadow-lg border-0">
            <div class="card-body p-5">
              <div class="text-center mb-4">
                <i class="bi bi-hospital text-primary" style="font-size: 3rem;"></i>
                <h2 class="mt-3">Login to HMS</h2>
                <p class="text-muted">Enter your credentials to continue</p>
              </div>

              <div v-if="error" class="alert alert-danger" role="alert">
                <i class="bi bi-exclamation-circle"></i> {{ error }}
              </div>

              <form @submit.prevent="handleLogin">
                <div class="mb-3">
                  <label class="form-label">Username</label>
                  <div class="input-group">
                    <span class="input-group-text">
                      <i class="bi bi-person"></i>
                    </span>
                    <input 
                      type="text" 
                      class="form-control" 
                      v-model="username"
                      placeholder="Enter username"
                      required
                    >
                  </div>
                </div>

                <div class="mb-3">
                  <label class="form-label">Password</label>
                  <div class="input-group">
                    <span class="input-group-text">
                      <i class="bi bi-lock"></i>
                    </span>
                    <input 
                      type="password" 
                      class="form-control" 
                      v-model="password"
                      placeholder="Enter password"
                      required
                    >
                  </div>
                </div>

                <button type="submit" class="btn btn-primary w-100 mb-3" :disabled="loading">
                  <span v-if="loading">
                    <span class="spinner-border spinner-border-sm me-2"></span>
                    Logging in...
                  </span>
                  <span v-else>
                    <i class="bi bi-box-arrow-in-right"></i> Login
                  </span>
                </button>

                <div class="text-center">
                  <p class="mb-0">Don't have an account? 
                    <router-link to="/register" class="text-primary">Register as Patient</router-link>
                  </p>
                </div>
              </form>

              <hr class="my-4">

              <div class="text-center">
                <small class="text-muted">
                  <strong>Demo Credentials:</strong><br>
                  Admin: admin / admin123
                </small>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

const handleLogin = async () => {
  error.value = ''
  loading.value = true

  try {
    await authStore.login({
      username: username.value,
      password: password.value
    })
  } catch (err) {
    error.value = err
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
}

.card {
  border-radius: 15px;
  animation: fadeInUp 0.6s ease-out;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.input-group-text {
  background-color: #f8f9fa;
}

.btn-primary {
  padding: 12px;
  font-weight: 500;
}
</style>