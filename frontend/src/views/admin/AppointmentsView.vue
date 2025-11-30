<template>
  <div class="appointments-view">
    <div class="container py-4">
      <h2 class="mb-4"><i class="bi bi-calendar-check"></i> All Appointments</h2>

      <div class="card mb-4">
        <div class="card-body">
          <div class="btn-group" role="group">
            <button 
              class="btn" 
              :class="statusFilter === '' ? 'btn-primary' : 'btn-outline-primary'"
              @click="filterByStatus('')">
              All
            </button>
            <button 
              class="btn" 
              :class="statusFilter === 'Booked' ? 'btn-primary' : 'btn-outline-primary'"
              @click="filterByStatus('Booked')">
              Booked
            </button>
            <button 
              class="btn" 
              :class="statusFilter === 'Completed' ? 'btn-primary' : 'btn-outline-primary'"
              @click="filterByStatus('Completed')">
              Completed
            </button>
            <button 
              class="btn" 
              :class="statusFilter === 'Cancelled' ? 'btn-primary' : 'btn-outline-primary'"
              @click="filterByStatus('Cancelled')">
              Cancelled
            </button>
          </div>
        </div>
      </div>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else class="card">
        <div class="card-body">
          <div v-if="appointments.length === 0" class="text-center text-muted py-4">
            No appointments found
          </div>
          <div v-else class="table-responsive">
            <table class="table table-hover">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Patient</th>
                  <th>Doctor</th>
                  <th>Date</th>
                  <th>Time</th>
                  <th>Status</th>
                  <th>Reason</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="apt in appointments" :key="apt.id">
                  <td>{{ apt.id }}</td>
                  <td>{{ apt.patient_name }}</td>
                  <td>{{ apt.doctor_name }}</td>
                  <td>{{ apt.appointment_date }}</td>
                  <td>{{ apt.appointment_time }}</td>
                  <td>
                    <span 
                      class="badge" 
                      :class="{
                        'bg-warning': apt.status === 'Booked',
                        'bg-success': apt.status === 'Completed',
                        'bg-danger': apt.status === 'Cancelled'
                      }">
                      {{ apt.status }}
                    </span>
                  </td>
                  <td>{{ apt.reason || 'N/A' }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminAPI } from '@/services/api'

const loading = ref(true)
const appointments = ref([])
const statusFilter = ref('')

const fetchAppointments = async () => {
  loading.value = true
  try {
    const response = await adminAPI.getAppointments(statusFilter.value)
    appointments.value = response.data
  } catch (error) {
    console.error('Error:', error)
  } finally {
    loading.value = false
  }
}

const filterByStatus = (status) => {
  statusFilter.value = status
  fetchAppointments()
}

onMounted(() => {
  fetchAppointments()
})
</script>

<style scoped>
.card {
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>