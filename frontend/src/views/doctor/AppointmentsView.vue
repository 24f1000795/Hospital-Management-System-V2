<template>
  <div class="doctor-appointments">
    <div class="container py-4">
      <h2 class="mb-4"><i class="bi bi-calendar-check"></i> My Appointments</h2>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else>
        <div v-for="apt in appointments" :key="apt.id" class="card mb-3">
          <div class="card-body">
            <div class="row">
              <div class="col-md-8">
                <h5>{{ apt.patient_name }}</h5>
                <p class="text-muted mb-1">
                  <i class="bi bi-calendar"></i> {{ apt.appointment_date }} at {{ apt.appointment_time }}
                </p>
                <p class="text-muted mb-0">Reason: {{ apt.reason || 'General checkup' }}</p>
              </div>
              <div class="col-md-4 text-end">
                <span class="badge bg-warning mb-2">{{ apt.status }}</span>
                <br>
                <button 
                  v-if="apt.status === 'Booked'" 
                  class="btn btn-sm btn-success me-2"
                  @click="showCompleteModal(apt)">
                  Complete
                </button>
                <button 
                  v-if="apt.status === 'Booked'" 
                  class="btn btn-sm btn-danger"
                  @click="cancelAppointment(apt.id)">
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Complete Appointment Modal -->
      <div class="modal" :class="{ 'show d-block': showModal }" v-if="showModal">
        <div class="modal-dialog">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Complete Appointment</h5>
              <button type="button" class="btn-close" @click="showModal = false"></button>
            </div>
            <div class="modal-body">
              <form @submit.prevent="completeAppointment">
                <div class="mb-3">
                  <label class="form-label">Diagnosis *</label>
                  <textarea class="form-control" v-model="treatmentForm.diagnosis" required rows="3"></textarea>
                </div>
                <div class="mb-3">
                  <label class="form-label">Prescription</label>
                  <textarea class="form-control" v-model="treatmentForm.prescription" rows="3"></textarea>
                </div>
                <div class="mb-3">
                  <label class="form-label">Notes</label>
                  <textarea class="form-control" v-model="treatmentForm.notes" rows="2"></textarea>
                </div>
                <div class="mb-3">
                  <label class="form-label">Next Visit Date</label>
                  <input type="date" class="form-control" v-model="treatmentForm.next_visit_date">
                </div>
                <div class="d-flex justify-content-end gap-2">
                  <button type="button" class="btn btn-secondary" @click="showModal = false">Cancel</button>
                  <button type="submit" class="btn btn-success">Complete Appointment</button>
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
import { ref, onMounted } from 'vue'
import { doctorAPI } from '@/services/api'

const loading = ref(true)
const appointments = ref([])
const showModal = ref(false)
const selectedAppointment = ref(null)
const treatmentForm = ref({
  diagnosis: '',
  prescription: '',
  notes: '',
  next_visit_date: ''
})

const fetchAppointments = async () => {
  try {
    const response = await doctorAPI.getAppointments()
    appointments.value = response.data
  } catch (error) {
    console.error('Error:', error)
  } finally {
    loading.value = false
  }
}

const showCompleteModal = (apt) => {
  selectedAppointment.value = apt
  showModal.value = true
}

const completeAppointment = async () => {
  try {
    await doctorAPI.completeAppointment(selectedAppointment.value.id, treatmentForm.value)
    alert('Appointment completed successfully!')
    showModal.value = false
    treatmentForm.value = { diagnosis: '', prescription: '', notes: '', next_visit_date: '' }
    fetchAppointments()
  } catch (error) {
    alert(error.response?.data?.error || 'Failed to complete appointment')
  }
}

const cancelAppointment = async (id) => {
  if (confirm('Are you sure you want to cancel this appointment?')) {
    try {
      await doctorAPI.cancelAppointment(id)
      alert('Appointment cancelled')
      fetchAppointments()
    } catch (error) {
      alert('Failed to cancel appointment')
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
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>