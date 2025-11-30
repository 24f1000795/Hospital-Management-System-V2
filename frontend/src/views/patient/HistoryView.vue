<template>
  <div class="patient-history">
    <div class="container py-4">
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2>
          <i class="bi bi-file-medical"></i> Medical History
        </h2>
        <button 
          class="btn btn-success" 
          @click="exportHistory"
          :disabled="exporting">
          <span v-if="exporting">
            <span class="spinner-border spinner-border-sm me-2"></span>
            Exporting...
          </span>
          <span v-else>
            <i class="bi bi-download"></i> Export as CSV
          </span>
        </button>
      </div>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else>
        <div v-if="history.length === 0" class="text-center text-muted py-5">
          <i class="bi bi-inbox" style="font-size: 3rem;"></i>
          <p class="mt-3">No medical history available yet</p>
          <router-link to="/patient/doctors" class="btn btn-primary">
            Book Your First Appointment
          </router-link>
        </div>

        <div v-else class="timeline">
          <div 
            v-for="(record, index) in history" 
            :key="record.id" 
            class="timeline-item mb-4">
            <div class="card">
              <div class="card-body">
                <div class="d-flex justify-content-between align-items-start mb-3">
                  <div>
                    <h5 class="card-title mb-1">
                      {{ record.doctor_name }}
                    </h5>
                    <p class="text-muted small mb-0">
                      {{ record.doctor_specialization }}
                    </p>
                  </div>
                  <div class="text-end">
                    <span class="badge bg-primary">
                      {{ record.appointment_date }}
                    </span>
                  </div>
                </div>

                <div v-if="record.treatment" class="treatment-details">
                  <div class="row">
                    <div class="col-md-12 mb-3">
                      <h6 class="text-primary mb-2">
                        <i class="bi bi-clipboard-pulse"></i> Diagnosis
                      </h6>
                      <p class="mb-0">{{ record.treatment.diagnosis }}</p>
                    </div>

                    <div class="col-md-6 mb-3" v-if="record.treatment.prescription">
                      <h6 class="text-success mb-2">
                        <i class="bi bi-capsule"></i> Prescription
                      </h6>
                      <p class="mb-0" style="white-space: pre-wrap;">{{ record.treatment.prescription }}</p>
                    </div>

                    <div class="col-md-6 mb-3" v-if="record.treatment.notes">
                      <h6 class="text-info mb-2">
                        <i class="bi bi-file-text"></i> Notes
                      </h6>
                      <p class="mb-0">{{ record.treatment.notes }}</p>
                    </div>

                    <div class="col-md-12" v-if="record.treatment.next_visit_date">
                      <div class="alert alert-warning mb-0">
                        <i class="bi bi-calendar-event"></i>
                        <strong>Next Visit:</strong> {{ record.treatment.next_visit_date }}
                      </div>
                    </div>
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
const exporting = ref(false)
const history = ref([])

const fetchHistory = async () => {
  try {
    const response = await patientAPI.getTreatmentHistory()
    history.value = response.data
  } catch (error) {
    console.error('Error:', error)
  } finally {
    loading.value = false
  }
}

const exportHistory = async () => {
  exporting.value = true
  try {
    const response = await patientAPI.exportTreatments()
    
    // Create blob and download
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `treatment_history_${Date.now()}.csv`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
    
    alert('Treatment history exported successfully!')
  } catch (error) {
    alert('Failed to export history')
  } finally {
    exporting.value = false
  }
}

onMounted(() => {
  fetchHistory()
})
</script>

<style scoped>
.card {
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  position: relative;
}

.timeline-item {
  position: relative;
  padding-left: 30px;
}

.timeline-item::before {
  content: '';
  position: absolute;
  left: 10px;
  top: 0;
  bottom: -30px;
  width: 2px;
  background: #dee2e6;
}

.timeline-item:last-child::before {
  display: none;
}

.timeline-item::after {
  content: '';
  position: absolute;
  left: 5px;
  top: 20px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #0d6efd;
  border: 2px solid white;
  box-shadow: 0 0 0 2px #0d6efd;
}

.treatment-details {
  background-color: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
}
</style>