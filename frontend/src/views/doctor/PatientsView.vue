<template>
  <div class="doctor-patients">
    <div class="container py-4">
      <h2 class="mb-4"><i class="bi bi-people"></i> My Patients</h2>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else>
        <div class="row g-4">
          <div v-for="patient in patients" :key="patient.id" class="col-md-6">
            <div class="card">
              <div class="card-body">
                <h5 class="card-title">{{ patient.full_name }}</h5>
                <p class="text-muted mb-2">
                  <i class="bi bi-telephone"></i> {{ patient.phone }}
                </p>
                <p class="text-muted mb-2" v-if="patient.blood_group">
                  <i class="bi bi-droplet"></i> Blood Group: {{ patient.blood_group }}
                </p>
                <p class="text-muted mb-3" v-if="patient.gender">
                  <i class="bi bi-person"></i> {{ patient.gender }}
                </p>
                <button 
                  class="btn btn-sm btn-primary" 
                  @click="viewHistory(patient.id)">
                  <i class="bi bi-file-medical"></i> View History
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Patient History Modal -->
        <div class="modal" :class="{ 'show d-block': showModal }" v-if="showModal">
          <div class="modal-dialog modal-lg">
            <div class="modal-content">
              <div class="modal-header">
                <h5 class="modal-title">Patient History</h5>
                <button type="button" class="btn-close" @click="showModal = false"></button>
              </div>
              <div class="modal-body">
                <div v-if="loadingHistory" class="text-center py-3">
                  <div class="spinner-border text-primary"></div>
                </div>
                <div v-else-if="patientHistory.length === 0" class="text-center text-muted py-3">
                  No history available
                </div>
                <div v-else>
                  <div v-for="record in patientHistory" :key="record.id" class="mb-3 pb-3 border-bottom">
                    <h6>{{ record.appointment_date }}</h6>
                    <p class="mb-1"><strong>Diagnosis:</strong> {{ record.treatment?.diagnosis }}</p>
                    <p class="mb-1" v-if="record.treatment?.prescription">
                      <strong>Prescription:</strong> {{ record.treatment.prescription }}
                    </p>
                    <p class="mb-0" v-if="record.treatment?.notes">
                      <strong>Notes:</strong> {{ record.treatment.notes }}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div class="modal-backdrop show" v-if="showModal"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { doctorAPI } from '@/services/api'

const loading = ref(true)
const loadingHistory = ref(false)
const patients = ref([])
const showModal = ref(false)
const patientHistory = ref([])

const fetchPatients = async () => {
  try {
    const response = await doctorAPI.getPatients()
    patients.value = response.data
  } catch (error) {
    console.error('Error:', error)
  } finally {
    loading.value = false
  }
}

const viewHistory = async (patientId) => {
  showModal.value = true
  loadingHistory.value = true
  try {
    const response = await doctorAPI.getPatientHistory(patientId)
    patientHistory.value = response.data
  } catch (error) {
    console.error('Error:', error)
  } finally {
    loadingHistory.value = false
  }
}

onMounted(() => {
  fetchPatients()
})
</script>

<style scoped>
.modal.show {
  background-color: rgba(0, 0, 0, 0.5);
}
.card {
  border: none;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>