<template>
  <div class="doctor-dashboard">
    <div class="container py-4">
      <h2 class="mb-4">
        <i class="bi bi-speedometer2"></i> Doctor Dashboard
      </h2>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else>
        <div class="row g-4 mb-4">
          <div class="col-md-4">
            <div class="card stat-card bg-primary text-white">
              <div class="card-body">
                <h6 class="text-uppercase">Today's Appointments</h6>
                <h2>{{ dashboard.today_appointments?.length || 0 }}</h2>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card stat-card bg-success text-white">
              <div class="card-body">
                <h6 class="text-uppercase">Total Patients</h6>
                <h2>{{ dashboard.total_patients || 0 }}</h2>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card stat-card bg-info text-white">
              <div class="card-body">
                <h6 class="text-uppercase">Completed</h6>
                <h2>{{ dashboard.completed_appointments || 0 }}</h2>
              </div>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-header bg-white">
            <h5 class="mb-0">Upcoming Appointments</h5>
          </div>
          <div class="card-body">
            <div v-if="dashboard.upcoming_appointments?.length === 0" class="text-center text-muted py-4">
              No upcoming appointments
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Time</th>
                    <th>Patient</th>
                    <th>Reason</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="apt in dashboard.upcoming_appointments" :key="apt.id">
                    <td>{{ apt.appointment_date }}</td>
                    <td>{{ apt.appointment_time }}</td>
                    <td>{{ apt.patient_name }}</td>
                    <td>{{ apt.reason || 'N/A' }}</td>
                    <td><span class="badge bg-warning">{{ apt.status }}</span></td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { doctorAPI } from '@/services/api'

const loading = ref(true)
const dashboard = ref({})

const fetchDashboard = async () => {
  try {
    const response = await doctorAPI.getDashboard()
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
.stat-card {
  border: none;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.card {
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>