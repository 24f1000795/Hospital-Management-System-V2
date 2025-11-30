<template>
  <nav class="navbar navbar-expand-lg navbar-dark bg-primary fixed-top">
    <div class="container-fluid">
      <router-link class="navbar-brand" to="/">
        <i class="bi bi-hospital"></i> HMS
      </router-link>
      
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
        <span class="navbar-toggler-icon"></span>
      </button>
      
      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav me-auto">
          <!-- Admin Links -->
          <template v-if="authStore.isAdmin">
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/dashboard">
                <i class="bi bi-speedometer2"></i> Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/doctors">
                <i class="bi bi-person-badge"></i> Doctors
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/patients">
                <i class="bi bi-people"></i> Patients
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/admin/appointments">
                <i class="bi bi-calendar-check"></i> Appointments
              </router-link>
            </li>
          </template>

          <!-- Doctor Links -->
          <template v-if="authStore.isDoctor">
            <li class="nav-item">
              <router-link class="nav-link" to="/doctor/dashboard">
                <i class="bi bi-speedometer2"></i> Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/doctor/appointments">
                <i class="bi bi-calendar-check"></i> Appointments
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/doctor/patients">
                <i class="bi bi-people"></i> My Patients
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/doctor/availability">
                <i class="bi bi-clock"></i> Availability
              </router-link>
            </li>
          </template>

          <!-- Patient Links -->
          <template v-if="authStore.isPatient">
            <li class="nav-item">
              <router-link class="nav-link" to="/patient/dashboard">
                <i class="bi bi-speedometer2"></i> Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/patient/doctors">
                <i class="bi bi-search"></i> Find Doctors
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/patient/appointments">
                <i class="bi bi-calendar-check"></i> My Appointments
              </router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/patient/history">
                <i class="bi bi-file-medical"></i> Medical History
              </router-link>
            </li>
          </template>
        </ul>

        <ul class="navbar-nav">
          <li class="nav-item dropdown">
            <a class="nav-link dropdown-toggle" href="#" id="navbarDropdown" role="button" data-bs-toggle="dropdown">
              <i class="bi bi-person-circle"></i> {{ authStore.userName }}
            </a>
            <ul class="dropdown-menu dropdown-menu-end">
              <li v-if="authStore.isPatient">
                <router-link class="dropdown-item" to="/patient/profile">
                  <i class="bi bi-person"></i> Profile
                </router-link>
              </li>
              <li><hr class="dropdown-divider"></li>
              <li>
                <a class="dropdown-item text-danger" href="#" @click.prevent="logout">
                  <i class="bi bi-box-arrow-right"></i> Logout
                </a>
              </li>
            </ul>
          </li>
        </ul>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

const logout = () => {
  authStore.logout()
}
</script>

<style scoped>
.navbar {
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.navbar-brand {
  font-weight: bold;
  font-size: 1.5rem;
}

.nav-link {
  margin: 0 0.5rem;
  transition: all 0.3s ease;
}

.nav-link:hover {
  transform: translateY(-2px);
}

.router-link-active {
  background-color: rgba(255, 255, 255, 0.1);
  border-radius: 5px;
}
</style>