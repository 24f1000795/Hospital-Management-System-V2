<template>
  <div class="patient-appointments">
    <div class="container py-4">
      <h2 class="mb-4">
        <i class="bi bi-calendar-check"></i> My Appointments
      </h2>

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
              Upcoming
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

      <div v-else>
        <div v-if="appointments.length === 0" class="text-center text-muted py-5">
          <i class="bi bi-calendar-x" style="font-size: 3rem;"></i>
          <p class="mt-3">No appointments found</p>
          <router-link to="/patient/doctors" class="btn btn-primary">
            Book New Appointment
          </router-link>
        </div>

        <div v-else class="row g-4">
          <div v-for="apt in appointments" :key="apt.id" class="col-md-6">
            <div class="card">
              <div class="card-body">
                <div class="d-flex justify-content-between align-items-start mb-3">
                  <div>
                    <h5 class="card-title mb-1">{{ apt.doctor_name }}</h5>
                    <p class="text-muted small mb-0">{{ apt.doctor_specialization }}</p>
                  </div>
                  <span 
                    class="badge" 
                    :class="{
                      'bg-warning': apt.status === 'Booked',
                      'bg-success': apt.status === 'Completed',
                      'bg-danger': apt.status === 'Cancelled'
                    }">
                    {{ apt.status }}
                  </span>
                </div>

                <div class="mb-3">
                  <p class="mb-1">
                    <i class="bi bi-calendar"></i> 
                    <strong>Date:</strong> {{ apt.appointment_date }}
                  </p>
                  <p class="mb-1">
                    <i class="bi bi-clock"></i> 
                    <strong>Time:</strong> {{ apt.appointment_time }}
                  </p>
                  <p class="mb-0" v-if="apt.reason">
                    <i class="bi bi-info-circle"></i> 
                    <strong>Reason:</strong> {{ apt.reason }}
                  </p>
                </div>

                <div v-if="apt.treatment" class="alert alert-info mb-3">
                  <h6 class="alert-heading">Treatment Details</h6>
                  <p class="mb-1"><strong>Diagnosis:</strong> {{ apt.treatment.diagnosis }}</p>
                  <p class="mb-1" v-if="apt.treatment.prescription">
                    <strong>Prescription:</strong> {{ apt.treatment.prescription }}
                  </p>
                  <p class="mb-0" v-if="apt.treatment.notes">
                    <strong>Notes:</strong> {{ apt.treatment.notes }}
                  </p>
                </div>

                <div v-if="apt.status === 'Booked'" class="d-flex gap-2">
                  <button 
                    class="btn btn-sm btn-outline-primary flex-fill" 
                    @click="showRescheduleModal(apt)">
                    <i class="bi bi-calendar-event"></i> Reschedule
                  </button>
                  <button 
                    class="btn btn-sm btn-outline-danger flex-fill" 
                    @click="cancelAppointment(apt.id)">
                    <i class="bi bi-x-circle"></i> Cancel
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Reschedule Modal -->
      <div class="modal" :class="{ 'show d-block': showModal }" v-if="showModal">
        <div class="modal-dialog">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Reschedule Appointment</h5>
              <button type="button" class="btn-close" @click="showModal = false"></button>
            </div>
            <div class="modal-body">
              <form @submit.prevent="rescheduleAppointment">
                <div class="mb-3">
                  <label class="form-label">New Date *</label>
                  <input 
                    type="date" 
                    class="form-control" 
                    v-model="rescheduleForm.appointment_date" 
                    required
                    :min="today">
                </div>
                <div class="mb-3">
                  <label class="form-label">New Time *</label>
                  <input 
                    type="time" 
                    class="form-control" 
                    v-model="rescheduleForm.appointment_time" 
                    required>
                </div>
                <div class="d-flex justify-content-end gap-2">
                  <button type="button" class="btn btn-secondary" @click="showModal = false">
                    Cancel
                  </button>
                  <button type="submit" class="btn btn-primary">
                    Confirm Reschedule
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
      <div class="modal-backdrop show" v-if="showModal"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { patientAPI } from '@/services/api'

const loading = ref(true)
const appointments = ref([])
const statusFilter = ref('')
const showModal = ref(false)
const selectedAppointment = ref(null)
const rescheduleForm = ref({
  appointment_date: '',
  appointment_time: ''
})

const today = computed(() => {
  const date = new Date()
  return date.toISOString().split('T')[0]
})

const fetchAppointments = async () => {
  loading.value = true
  try {
    const response = await patientAPI.getAppointments(statusFilter.value)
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

const showRescheduleModal = (apt) => {
  selectedAppointment.value = apt
  rescheduleForm.value = {
    appointment_date: apt.appointment_date,
    appointment_time: apt.appointment_time
  }
  showModal.value = true
}

const rescheduleAppointment = async () => {
  try {
    await patientAPI.rescheduleAppointment(
      selectedAppointment.value.id,
      rescheduleForm.value
    )
    alert('Appointment rescheduled successfully!')
    showModal.value = false
    fetchAppointments()
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to reschedule appointment')
  }
}

const cancelAppointment = async (id) => {
  if (confirm('Are you sure you want to cancel this appointment?')) {
    try {
      await patientAPI.cancelAppointment(id)
      alert('Appointment cancelled successfully!')
      fetchAppointments()
    } catch (error) {
      alert(error.response?.data?.error || 'Failed to cancel appointment')
    }
  }
}

onMounted(() => {
  fetchAppointments()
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
  transform: translateY(-3px);
}

.alert-info {
  background-color: #e7f3ff;
  border-color: #b3d9ff;
}
</style>