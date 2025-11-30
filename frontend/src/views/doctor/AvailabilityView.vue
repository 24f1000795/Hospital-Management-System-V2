<template>
  <div class="doctor-availability">
    <div class="container py-4">
      <h2 class="mb-4">
        <i class="bi bi-clock"></i> Set Availability (Next 7 Days)
      </h2>

      <div class="card">
        <div class="card-body">
          <form @submit.prevent="saveAvailability">
            <div class="row g-3">
              <div 
                v-for="(day, index) in availabilityDays" 
                :key="index" 
                class="col-md-6">
                <div class="card">
                  <div class="card-header bg-light">
                    <div class="form-check">
                      <input 
                        class="form-check-input" 
                        type="checkbox" 
                        v-model="day.is_available"
                        :id="`available-${index}`">
                      <label class="form-check-label fw-bold" :for="`available-${index}`">
                        {{ day.day_name }} - {{ day.date }}
                      </label>
                    </div>
                  </div>
                  <div class="card-body" v-if="day.is_available">
                    <div class="row g-2">
                      <div class="col-6">
                        <label class="form-label small">Start Time</label>
                        <input 
                          type="time" 
                          class="form-control" 
                          v-model="day.start_time"
                          required>
                      </div>
                      <div class="col-6">
                        <label class="form-label small">End Time</label>
                        <input 
                          type="time" 
                          class="form-control" 
                          v-model="day.end_time"
                          required>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div class="mt-4">
              <button type="submit" class="btn btn-primary" :disabled="saving">
                <span v-if="saving">
                  <span class="spinner-border spinner-border-sm me-2"></span>
                  Saving...
                </span>
                <span v-else>
                  <i class="bi bi-save"></i> Save Availability
                </span>
              </button>
            </div>
          </form>

          <div v-if="success" class="alert alert-success mt-3">
            <i class="bi bi-check-circle"></i> Availability saved successfully!
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { doctorAPI } from '@/services/api'

const saving = ref(false)
const success = ref(false)
const availabilityDays = ref([])

const initializeAvailability = () => {
  const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
  const today = new Date()
  
  availabilityDays.value = Array.from({ length: 7 }, (_, i) => {
    const date = new Date(today)
    date.setDate(today.getDate() + i)
    
    return {
      date: date.toISOString().split('T')[0],
      day_name: days[date.getDay()],
      start_time: '09:00',
      end_time: '17:00',
      is_available: false
    }
  })
}

const loadExistingAvailability = async () => {
  try {
    const response = await doctorAPI.getAvailability()
    const existing = response.data
    
    existing.forEach(avail => {
      const day = availabilityDays.value.find(d => d.date === avail.date)
      if (day) {
        day.is_available = avail.is_available
        day.start_time = avail.start_time
        day.end_time = avail.end_time
      }
    })
  } catch (error) {
    console.error('Error loading availability:', error)
  }
}

const saveAvailability = async () => {
  saving.value = true
  success.value = false
  
  try {
    const availability = availabilityDays.value.map(day => ({
      date: day.date,
      start_time: day.start_time,
      end_time: day.end_time,
      is_available: day.is_available
    }))
    
    await doctorAPI.setAvailability({ availability })
    success.value = true
    
    setTimeout(() => {
      success.value = false
    }, 3000)
  } catch (error) {
    alert('Failed to save availability')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  initializeAvailability()
  loadExistingAvailability()
})
</script>

<style scoped>
.card {
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>