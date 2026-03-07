<template>
  <div class="admin-dashboard">
    <div class="container py-4">
      <h2 class="mb-4">
        <i class="bi bi-speedometer2"></i> Admin Dashboard
      </h2>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else>
        <!-- Stat Cards -->
        <div class="row g-4 mb-4">
          <div class="col-md-3">
            <div class="card stat-card bg-primary text-white h-100">
              <div class="card-body">
                <div class="d-flex justify-content-between align-items-center">
                  <div>
                    <h6 class="text-uppercase mb-2">Total Doctors</h6>
                    <h2 class="mb-0">{{ stats.total_doctors || 0 }}</h2>
                  </div>
                  <i class="bi bi-person-badge fs-1 opacity-50"></i>
                </div>
              </div>
              <div class="card-footer bg-transparent border-0">
                <router-link to="/admin/doctors" class="text-white text-decoration-none small">
                  View Detail <i class="bi bi-arrow-right"></i>
                </router-link>
              </div>
            </div>
          </div>

          <div class="col-md-3">
            <div class="card stat-card bg-success text-white h-100">
              <div class="card-body">
                <div class="d-flex justify-content-between align-items-center">
                  <div>
                    <h6 class="text-uppercase mb-2">Total Patients</h6>
                    <h2 class="mb-0">{{ stats.total_patients || 0 }}</h2>
                  </div>
                  <i class="bi bi-people fs-1 opacity-50"></i>
                </div>
              </div>
              <div class="card-footer bg-transparent border-0">
                <router-link to="/admin/patients" class="text-white text-decoration-none small">
                  View Detail <i class="bi bi-arrow-right"></i>
                </router-link>
              </div>
            </div>
          </div>

          <div class="col-md-3">
            <div class="card stat-card bg-info text-white h-100">
              <div class="card-body">
                <div class="d-flex justify-content-between align-items-center">
                  <div>
                    <h6 class="text-uppercase mb-2">Appointments</h6>
                    <h2 class="mb-0">{{ stats.total_appointments || 0 }}</h2>
                  </div>
                  <i class="bi bi-calendar-event fs-1 opacity-50"></i>
                </div>
              </div>
              <div class="card-footer bg-transparent border-0">
                <router-link to="/admin/appointments" class="text-white text-decoration-none small">
                  View Detail <i class="bi bi-arrow-right"></i>
                </router-link>
              </div>
            </div>
          </div>

          <div class="col-md-3">
            <div class="card stat-card bg-warning text-white h-100">
              <div class="card-body">
                <div class="d-flex justify-content-between align-items-center">
                  <div>
                    <h6 class="text-uppercase mb-2">Pending</h6>
                    <h2 class="mb-0">{{ stats.pending_appointments || 0 }}</h2>
                  </div>
                  <i class="bi bi-clock-history fs-1 opacity-50"></i>
                </div>
              </div>
              <div class="card-footer bg-transparent border-0">
                <router-link :to="{ name: 'admin-appointments', query: { status: 'Booked' } }" class="text-white text-decoration-none small">
                  View Detail <i class="bi bi-arrow-right"></i>
                </router-link>
              </div>
            </div>
          </div>
        </div>

        <div class="row g-4">
          <!-- Recent Activity or Quick Links -->
          <div class="col-md-6">
            <div class="card h-100">
              <div class="card-header bg-white">
                <h5 class="mb-0">Quick Actions</h5>
              </div>
              <div class="card-body">
                <div class="list-group">
                  <router-link to="/admin/doctors" class="list-group-item list-group-item-action">
                    <i class="bi bi-plus-circle me-2"></i> Add New Doctor
                  </router-link>
                  <router-link to="/admin/appointments" class="list-group-item list-group-item-action">
                    <i class="bi bi-calendar-check me-2"></i> Manage All Appointments
                  </router-link>
                  <router-link to="/admin/patients" class="list-group-item list-group-item-action">
                    <i class="bi bi-people me-2"></i> View Patient Records
                  </router-link>
                </div>
              </div>
            </div>
          </div>

          <div class="col-md-6">
            <div class="card h-100">
              <div class="card-header bg-white">
                <h5 class="mb-0">System Summary</h5>
              </div>
              <div class="card-body">
                <ul class="list-group list-group-flush">
                  <li class="list-group-item d-flex justify-content-between align-items-center">
                    Completed Appointments
                    <span class="badge bg-success rounded-pill">{{ stats.completed_appointments || 0 }}</span>
                  </li>
                  <li class="list-group-item d-flex justify-content-between align-items-center">
                    Total Revenue (Simulated)
                    <span class="fw-bold text-success">$ {{ (stats.completed_appointments * 50).toFixed(2) }}</span>
                  </li>
                  <li class="list-group-item d-flex justify-content-between align-items-center">
                    Active Users
                    <span class="badge bg-info rounded-pill">{{ stats.total_doctors + stats.total_patients + 1 }}</span>
                  </li>
                </ul>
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

const loading = ref(true)
const stats = ref({})

const fetchStats = async () => {
  try {
    const response = await adminAPI.getDashboard()
    stats.value = response.data
  } catch (error) {
    console.error('Error fetching admin stats:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.stat-card {
  border: none;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.card {
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>