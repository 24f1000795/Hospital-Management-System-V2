<template>
  <div class="patient-doctors">
    <div class="container py-4">
      <h2 class="mb-4"><i class="bi bi-search"></i> Find Doctors</h2>

      <div class="card mb-4">
        <div class="card-body">
          <div class="row g-3">
            <div class="col-md-6">
              <input 
                type="text" 
                class="form-control" 
                placeholder="Search by name or specialization..."
                v-model="searchQuery"
                @input="searchDoctors"
              >
            </div>
            <div class="col-md-6">
              <select class="form-select" v-model="departmentFilter" @change="searchDoctors">
                <option value="">All Departments</option>
                <option v-for="dept in departments" :key="dept.id" :value="dept.id">
                  {{ dept.name }}
                </option>
              </select>
              <small class="text-muted d-block mt-1" v-if="departments.length > 0">
                {{ departments.length }} departments available
              </small>
              <small class="text-danger d-block mt-1" v-else>
                Loading departments...
              </small>
            </div>
          </div>
        </div>
      </div>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else class="row g-4">
        <div v-for="doctor in doctors" :key="doctor.id" class="col-md-6">
          <div class="card h-100">
            <div class="card-body">
              <h5 class="card-title">{{ doctor.full_name }}</h5>
              <p class="text-muted mb-2">
                <i class="bi bi-hospital"></i> {{ doctor.specialization }}
              </p>
              <p class="text-muted mb-2">
                <i class="bi bi-building"></i> {{ doctor.department }}
              </p>
              <p class="text-muted mb-3">
                <i class="bi bi-briefcase"></i> {{ doctor.experience_years }} years experience
              </p>
              
              <h6 class="mb-2">Available Slots:</h6>
              <div v-if="doctor.availability && doctor.availability.length > 0" class="mb-3">
                <div v-for="avail in doctor.availability.slice(0, 3)" :key="avail.id" class="badge bg-light text-dark me-2 mb-2">
                  {{ avail.date }}: {{ avail.start_time }} - {{ avail.end_time }}
                </div>
              </div>
              <div v-else class="text-muted small mb-3">
                No available slots
              </div>

              <button 
                class="btn btn-primary w-100" 
                @click="bookAppointment(doctor)"
                :disabled="!doctor.availability || doctor.availability.length === 0">
                <i class="bi bi-calendar-plus"></i> Book Appointment
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Book Appointment Modal -->
      <div class="modal" :class="{ 'show d-block': showModal }" v-if="showModal">
        <div class="modal-dialog">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Book Appointment with {{ selectedDoctor?.full_name }}</h5>
              <button type="button" class="btn-close" @click="showModal = false"></button>
            </div>
            <div class="modal-body">
              <form @submit.prevent="confirmBooking">
                <div class="mb-3">
                  <label class="form-label">Select Date *</label>
                  <select class="form-select" v-model="bookingForm.appointment_date" required @change="updateTimeSlots">
                    <option value="">Choose a date</option>
                    <option v-for="avail in selectedDoctor?.availability" :key="avail.id" :value="avail.date">
                      {{ avail.date }} ({{ avail.start_time }} - {{ avail.end_time }})
                    </option>
                  </select>
                </div>
                <div class="mb-3">
                  <label class="form-label">Select Time *</label>
                  <input type="time" class="form-control" v-model="bookingForm.appointment_time" required>
                </div>
                <div class="mb-3">
                  <label class="form-label">Reason for Visit</label>
                  <textarea class="form-control" v-model="bookingForm.reason" rows="3"></textarea>
                </div>
                <div class="d-flex justify-content-end gap-2">
                  <button type="button" class="btn btn-secondary" @click="showModal = false">Cancel</button>
                  <button type="submit" class="btn btn-primary">Confirm Booking</button>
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
import { patientAPI } from '@/services/api'
import { useRouter } from 'vue-router'

const router = useRouter()
const loading = ref(true)
const doctors = ref([])
const departments = ref([])
const searchQuery = ref('')
const departmentFilter = ref('')
const showModal = ref(false)
const selectedDoctor = ref(null)
const bookingForm = ref({
  doctor_id: null,
  appointment_date: '',
  appointment_time: '',
  reason: ''
})

const fetchDoctors = async () => {
  loading.value = true
  try {
    const response = await patientAPI.searchDoctors(searchQuery.value, departmentFilter.value)
    doctors.value = response.data
  } catch (error) {
    console.error('Error:', error)
  } finally {
    loading.value = false
  }
}

const fetchDepartments = async () => {
  try {
    const response = await patientAPI.getDepartments()
    departments.value = response.data
    console.log('Departments loaded:', departments.value)
    
    if (departments.value.length === 0) {
      console.warn('No departments found!')
    }
  } catch (error) {
    console.error('Error fetching departments:', error)
  }
}

const searchDoctors = () => {
  fetchDoctors()
}

const bookAppointment = (doctor) => {
  selectedDoctor.value = doctor
  bookingForm.value.doctor_id = doctor.id
  showModal.value = true
}

const updateTimeSlots = () => {
  // Time slots can be generated based on availability
}

const confirmBooking = async () => {
  try {
    await patientAPI.bookAppointment(bookingForm.value)
    alert('Appointment booked successfully!')
    showModal.value = false
    router.push('/patient/appointments')
  } catch (error) {
    alert(error.response?.data?.error || 'Booking failed')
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