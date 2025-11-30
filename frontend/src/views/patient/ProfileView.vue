<template>
  <div class="patient-profile">
    <div class="container py-4">
      <h2 class="mb-4">
        <i class="bi bi-person"></i> My Profile
      </h2>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else class="row">
        <div class="col-md-8">
          <div class="card">
            <div class="card-header bg-primary text-white">
              <h5 class="mb-0">Personal Information</h5>
            </div>
            <div class="card-body">
              <div v-if="success" class="alert alert-success">
                <i class="bi bi-check-circle"></i> Profile updated successfully!
              </div>

              <div v-if="error" class="alert alert-danger">
                <i class="bi bi-exclamation-circle"></i> {{ error }}
              </div>

              <form @submit.prevent="updateProfile">
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Full Name *</label>
                    <input 
                      type="text" 
                      class="form-control" 
                      v-model="form.full_name" 
                      required>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Phone *</label>
                    <input 
                      type="tel" 
                      class="form-control" 
                      v-model="form.phone" 
                      required>
                  </div>
                </div>

                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Date of Birth</label>
                    <input 
                      type="date" 
                      class="form-control" 
                      v-model="form.date_of_birth">
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Gender</label>
                    <select class="form-select" v-model="form.gender">
                      <option value="">Select Gender</option>
                      <option value="Male">Male</option>
                      <option value="Female">Female</option>
                      <option value="Other">Other</option>
                    </select>
                  </div>
                </div>

                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Blood Group</label>
                    <select class="form-select" v-model="form.blood_group">
                      <option value="">Select Blood Group</option>
                      <option value="A+">A+</option>
                      <option value="A-">A-</option>
                      <option value="B+">B+</option>
                      <option value="B-">B-</option>
                      <option value="O+">O+</option>
                      <option value="O-">O-</option>
                      <option value="AB+">AB+</option>
                      <option value="AB-">AB-</option>
                    </select>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Emergency Contact</label>
                    <input 
                      type="tel" 
                      class="form-control" 
                      v-model="form.emergency_contact"
                      placeholder="Emergency contact number">
                  </div>
                </div>

                <div class="mb-3">
                  <label class="form-label">Address</label>
                  <textarea 
                    class="form-control" 
                    v-model="form.address" 
                    rows="3"></textarea>
                </div>

                <button type="submit" class="btn btn-primary" :disabled="saving">
                  <span v-if="saving">
                    <span class="spinner-border spinner-border-sm me-2"></span>
                    Updating...
                  </span>
                  <span v-else>
                    <i class="bi bi-save"></i> Update Profile
                  </span>
                </button>
              </form>
            </div>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card">
            <div class="card-header bg-white">
              <h5 class="mb-0">Account Details</h5>
            </div>
            <div class="card-body">
              <p class="mb-2">
                <strong>Username:</strong><br>
                {{ authStore.user?.username }}
              </p>
              <p class="mb-2">
                <strong>Email:</strong><br>
                {{ authStore.user?.email }}
              </p>
              <p class="mb-2">
                <strong>Account Type:</strong><br>
                <span class="badge bg-success">Patient</span>
              </p>
              <hr>
              <p class="text-muted small mb-0">
                To change your email or password, please contact support.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { patientAPI } from '@/services/api'

const authStore = useAuthStore()

const loading = ref(true)
const saving = ref(false)
const success = ref(false)
const error = ref('')

const form = ref({
  full_name: '',
  phone: '',
  date_of_birth: '',
  gender: '',
  address: '',
  blood_group: '',
  emergency_contact: ''
})

const loadProfile = async () => {
  try {
    if (authStore.profile) {
      form.value = { ...authStore.profile }
    }
  } catch (err) {
    error.value = 'Failed to load profile'
  } finally {
    loading.value = false
  }
}

const updateProfile = async () => {
  saving.value = true
  success.value = false
  error.value = ''

  try {
    await patientAPI.updateProfile(form.value)
    await authStore.fetchProfile()
    success.value = true
    
    setTimeout(() => {
      success.value = false
    }, 3000)
  } catch (err) {
    error.value = err.response?.data?.error || 'Failed to update profile'
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadProfile()
})
</script>

<style scoped>
.card {
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>