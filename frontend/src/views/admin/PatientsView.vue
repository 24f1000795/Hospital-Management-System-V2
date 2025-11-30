<template>
  <div class="patients-view">
    <div class="container py-4">
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2><i class="bi bi-people"></i> Manage Patients</h2>
      </div>

      <div class="card mb-4">
        <div class="card-body">
          <input 
            type="text" 
            class="form-control" 
            placeholder="Search by name or phone..."
            v-model="searchQuery"
            @input="searchPatients"
          >
        </div>
      </div>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else class="row g-4">
        <div v-for="patient in patients" :key="patient.id" class="col-md-6">
          <div class="card h-100">
            <div class="card-body">
              <div class="d-flex justify-content-between">
                <div>
                  <h5 class="card-title">{{ patient.full_name }}</h5>
                  <p class="text-muted mb-2">
                    <i class="bi bi-telephone"></i> {{ patient.phone }}
                  </p>
                  <p class="text-muted mb-2" v-if="patient.blood_group">
                    <i class="bi bi-droplet"></i> Blood Group: {{ patient.blood_group }}
                  </p>
                  <p class="text-muted mb-2" v-if="patient.gender">
                    <i class="bi bi-person"></i> {{ patient.gender }}
                  </p>
                  <p class="text-muted mb-0" v-if="patient.date_of_birth">
                    <i class="bi bi-calendar"></i> DOB: {{ patient.date_of_birth }}
                  </p>
                </div>
                <div>
                  <button class="btn btn-sm btn-outline-danger" @click="deletePatient(patient.id)">
                    <i class="bi bi-trash"></i>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminAPI } from '@/services/api'

const patients = ref([])
const loading = ref(true)
const searchQuery = ref('')

const fetchPatients = async () => {
  try {
    const response = await adminAPI.getPatients(searchQuery.value)
    patients.value = response.data
  } catch (error) {
    console.error('Error:', error)
  } finally {
    loading.value = false
  }
}

const searchPatients = () => {
  loading.value = true
  fetchPatients()
}

const deletePatient = async (id) => {
  if (confirm('Are you sure you want to deactivate this patient?')) {
    try {
      await adminAPI.deletePatient(id)
      alert('Patient deactivated successfully!')
      fetchPatients()
    } catch (error) {
      alert('Failed to delete patient')
    }
  }
}

onMounted(() => {
  fetchPatients()
})
</script>

<style scoped>
.card {
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.card:hover {
  transform: translateY(-5px);
}
</style>