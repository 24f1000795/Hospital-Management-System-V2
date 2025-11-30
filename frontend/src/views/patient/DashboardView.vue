<template>
  <div class="patient-dashboard">
    <div class="container py-4">
      <h2 class="mb-4">
        <i class="bi bi-speedometer2"></i> Patient Dashboard
      </h2>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else>
        <!-- Upcoming Appointments -->
        <div class="card mb-4">
          <div class="card-header bg-primary text-white">
            <h5 class="mb-0">
              <i class="bi bi-calendar-check"></i> Upcoming Appointments
            </h5>
          </div>
          <div class="card-body">
            <div v-if="dashboard.upcoming_appointments?.length === 0" class="text-center text-muted py-4">
              No upcoming appointments
              <br>
              <router-link to="/patient/doctors" class="btn btn-primary mt-3">
                Book an Appointment
              </router-link>
            </div>
            <div v-else>
              <div v-for="apt in dashboard.upcoming_appointments" :key="apt.id" class="mb-3">
                <div class="d-flex justify-content-between align-items-center p-3 border rounded">
                  <div>
                    <h6 class="mb-1">{{ apt.doctor_name }}</h6>
                    <p class="text-muted mb-0">
                      <i class="bi bi-calendar"></i> {{ apt.appointment_date }} at {{ apt.appointment_time }}
                    </p>
                    <small class="text-muted">{{ apt.doctor_specialization }}</small>
                  </div>
                  <span class="badge bg-warning">{{ apt.status }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Available Departments -->
        <div class="card">
          <div class="card-header bg-white">
            <h5 class="mb-0">
              <i class="bi bi-building"></i> Available Departments
            </h5>
          </div>
          <div class="card-body">
            <div class="row g-3">
              <div v-for="dept in dashboard.departments" :key="dept.id" class="col-md-4">
                <div class="card h-100 border-primary">
                  <div class="card-body text-center">
                    <i class="bi bi-hospital text-primary" style="font-size: 2rem;"></i>
                    <h6 class="mt-2">{{ dept.name }}</h6>
                    <p class="text-muted small">{{ dept.description }}</p>
                    <router-link 
                      :to="{ name: 'patient-doctors', query: { department_id: dept.id } }" 
                      class="btn btn-sm btn-outline-primary">
                      Find Doctors
                    </router-link>
                  </div>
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
import { patientAPI } from '@/services/api'

const loading = ref(true)
const dashboard = ref({})

const fetchDashboard = async () => {
  try {
    const response = await patientAPI.getDashboard()
    dashboard.value = response.data
  } catch (error) {
    console.error('Error:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchDashboard()
})
</script>

<style scoped>
.card {
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>