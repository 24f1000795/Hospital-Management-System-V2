<template>
  <div class="doctors-view">
    <div class="container py-4">
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2><i class="bi bi-person-badge"></i> Manage Doctors</h2>
        <button class="btn btn-primary" @click="showAddModal = true">
          <i class="bi bi-plus-circle"></i> Add Doctor
        </button>
      </div>

      <div class="card mb-4">
        <div class="card-body">
          <input 
            type="text" 
            class="form-control" 
            placeholder="Search by name or specialization..."
            v-model="searchQuery"
            @input="searchDoctors"
          >
        </div>
      </div>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else class="row g-4">
        <div v-for="doctor in doctors" :key="doctor.id" class="col-md-6">
          <div class="card h-100">
            <div class="card-body">
              <div class="d-flex justify-content-between">
                <div>
                  <h5 class="card-title">{{ doctor.full_name }}</h5>
                  <p class="text-muted mb-2">
                    <i class="bi bi-hospital"></i> {{ doctor.specialization }}
                  </p>
                  <p class="text-muted mb-2">
                    <i class="bi bi-building"></i> {{ doctor.department }}
                  </p>
                  <p class="text-muted mb-0">
                    <i class="bi bi-telephone"></i> {{ doctor.phone || 'N/A' }}
                  </p>
                </div>
                <div>
                  <button class="btn btn-sm btn-outline-primary me-2" @click="editDoctor(doctor)">
                    <i class="bi bi-pencil"></i>
                  </button>
                  <button class="btn btn-sm btn-outline-danger" @click="deleteDoctor(doctor.id)">
                    <i class="bi bi-trash"></i>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Add/Edit Doctor Modal -->
      <div class="modal" :class="{ 'show d-block': showAddModal || showEditModal }" v-if="showAddModal || showEditModal">
        <div class="modal-dialog modal-lg">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">{{ showEditModal ? 'Edit Doctor' : 'Add Doctor' }}</h5>
              <button type="button" class="btn-close" @click="closeModal"></button>
            </div>
            <div class="modal-body">
              <form @submit.prevent="saveDoctor">
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Username *</label>
                    <input type="text" class="form-control" v-model="form.username" required :disabled="showEditModal">
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Email *</label>
                    <input type="email" class="form-control" v-model="form.email" required>
                  </div>
                </div>

                <div class="row" v-if="!showEditModal">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Password *</label>
                    <input type="password" class="form-control" v-model="form.password" :required="!showEditModal">
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Full Name *</label>
                    <input type="text" class="form-control" v-model="form.full_name" required>
                  </div>
                </div>

                <div class="row" v-else>
                  <div class="col-md-12 mb-3">
                    <label class="form-label">Full Name *</label>
                    <input type="text" class="form-control" v-model="form.full_name" required>
                  </div>
                </div>

                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Department *</label>
                    <select class="form-select" v-model="form.department_id" required @change="onDepartmentChange">
                      <option value="" disabled>Select Department</option>
                      <option v-for="dept in departments" :key="dept.id" :value="dept.id">
                        {{ dept.name }}
                      </option>
                    </select>
                    <small class="text-danger" v-if="departments.length === 0">
                    </small>
                    <small class="text-muted" v-else>
                      {{ departments.length }} departments available
                    </small>
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Specialization *</label>
                    <input type="text" class="form-control" v-model="form.specialization" required placeholder="e.g., Cardiology, Neurology">
                  </div>
                </div>

                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Phone</label>
                    <input type="tel" class="form-control" v-model="form.phone">
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Experience (Years)</label>
                    <input type="number" class="form-control" v-model="form.experience_years">
                  </div>
                </div>

                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Qualification</label>
                    <input type="text" class="form-control" v-model="form.qualification">
                  </div>
                  <div class="col-md-6 mb-3">
                    <label class="form-label">Consultation Fee</label>
                    <input type="number" class="form-control" v-model="form.consultation_fee" step="0.01">
                  </div>
                </div>

                <div class="d-flex justify-content-end gap-2">
                  <button type="button" class="btn btn-secondary" @click="closeModal">Cancel</button>
                  <button type="submit" class="btn btn-primary" :disabled="saving">
                    {{ saving ? 'Saving...' : 'Save' }}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
      <div class="modal-backdrop show" v-if="showAddModal || showEditModal"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminAPI } from '@/services/api'

const doctors = ref([])
const departments = ref([])
const loading = ref(true)
const saving = ref(false)
const showAddModal = ref(false)
const showEditModal = ref(false)
const searchQuery = ref('')

const form = ref({
  username: '',
  email: '',
  password: '',
  full_name: '',
  department_id: '',
  specialization: '',
  phone: '',
  qualification: '',
  experience_years: null,
  consultation_fee: 0
})

const onDepartmentChange = (event) => {
  console.log('Department selected:', event.target.value)
  form.value.department_id = event.target.value
}

const fetchDoctors = async () => {
  try {
    const response = await adminAPI.getDoctors(searchQuery.value)
    doctors.value = response.data
  } catch (error) {
    console.error('Error fetching doctors:', error)
  } finally {
    loading.value = false
  }
}

const fetchDepartments = async () => {
  try {
    const response = await adminAPI.getDepartments()
    departments.value = response.data
    console.log('Departments loaded:', departments.value.length)
    
    // If no departments exist, show warning
    if (departments.value.length === 0) {
      console.warn('No departments found! The database might need initialization.')
    }
  } catch (error) {
    console.error('Error fetching departments:', error)
    /*alert('Failed to load departments. Please refresh the page.') */
  }
}

const searchDoctors = () => {
  loading.value = true
  fetchDoctors()
}

const editDoctor = (doctor) => {
  form.value = { ...doctor }
  showEditModal.value = true
}

const saveDoctor = async () => {
  saving.value = true
  try {
    const doctorData = { ...form.value }
    
    // Validate department_id
    if (!doctorData.department_id || doctorData.department_id === '') {
      alert('Please select a department')
      saving.value = false
      return
    }
    
    // Convert to number
    doctorData.department_id = parseInt(doctorData.department_id)
    
    // Log the data being sent
    console.log('Sending doctor data:', doctorData)
    
    if (showEditModal.value) {
      await adminAPI.updateDoctor(doctorData.id, doctorData)
      alert('Doctor updated successfully!')
    } else {
      await adminAPI.createDoctor(doctorData)
      alert('Doctor created successfully!')
    }
    closeModal()
    fetchDoctors()
  } catch (error) {
    console.error('Error details:', error)
    console.error('Error response:', error.response)
    
    let errorMessage = 'Operation failed'
    if (error.response?.data?.error) {
      errorMessage = error.response.data.error
    } else if (error.response?.data) {
      errorMessage = JSON.stringify(error.response.data)
    } else if (error.message) {
      errorMessage = error.message
    }
    
    alert('Error: ' + errorMessage)
  } finally {
    saving.value = false
  }
}

const deleteDoctor = async (id) => {
  if (confirm('Are you sure you want to deactivate this doctor?')) {
    try {
      await adminAPI.deleteDoctor(id)
      alert('Doctor deactivated successfully!')
      fetchDoctors()
    } catch (error) {
      alert(error.response?.data?.error || 'Delete failed')
    }
  }
}

const closeModal = () => {
  showAddModal.value = false
  showEditModal.value = false
  form.value = {
    username: '',
    email: '',
    password: '',
    full_name: '',
    department_id: '',
    specialization: '',
    phone: '',
    qualification: '',
    experience_years: null,
    consultation_fee: 0
  }
}

onMounted(() => {
  fetchDoctors()
  fetchDepartments()
})
</script>

<style scoped>
.modal.show {
  background-color: rgba(0, 0, 0, 0.5);
}

.card {
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.card:hover {
  transform: translateY(-5px);
}
</style>