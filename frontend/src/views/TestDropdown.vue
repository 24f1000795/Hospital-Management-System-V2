<template>
  <div class="container py-5">
    <h1>Dropdown Test Page</h1>
    
    <div class="card mb-4">
      <div class="card-header">
        <h5>Test 1: Basic Dropdown</h5>
      </div>
      <div class="card-body">
        <label class="form-label">Select a fruit:</label>
        <select class="form-select" v-model="selectedFruit" @change="onFruitChange">
          <option value="">Choose a fruit</option>
          <option value="apple">Apple</option>
          <option value="banana">Banana</option>
          <option value="orange">Orange</option>
        </select>
        <p class="mt-2">Selected: <strong>{{ selectedFruit || 'None' }}</strong></p>
      </div>
    </div>

    <div class="card mb-4">
      <div class="card-header">
        <h5>Test 2: Departments Dropdown (From API)</h5>
      </div>
      <div class="card-body">
        <label class="form-label">Select Department:</label>
        <select class="form-select" v-model="selectedDept" @change="onDeptChange">
          <option value="">Choose department</option>
          <option v-for="dept in departments" :key="dept.id" :value="dept.id">
            {{ dept.name }}
          </option>
        </select>
        <p class="mt-2">
          Selected ID: <strong>{{ selectedDept || 'None' }}</strong>
        </p>
        <p class="text-muted">
          Total departments: {{ departments.length }}
        </p>
        
        <h6 class="mt-3">Departments Data:</h6>
        <pre class="bg-light p-2">{{ JSON.stringify(departments, null, 2) }}</pre>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h5>Console Logs</h5>
      </div>
      <div class="card-body">
        <p>Check browser console (F12) for logs</p>
        <button class="btn btn-primary" @click="testAPI">Test API Connection</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { patientAPI } from '@/services/api'

const selectedFruit = ref('')
const selectedDept = ref('')
const departments = ref([])

const onFruitChange = (event) => {
  console.log('Fruit selected:', event.target.value)
}

const onDeptChange = (event) => {
  console.log('Department selected:', event.target.value)
  console.log('Department object:', departments.value.find(d => d.id === parseInt(event.target.value)))
}

const fetchDepartments = async () => {
  console.log('Fetching departments...')
  try {
    const response = await patientAPI.getDepartments()
    console.log('API Response:', response)
    departments.value = response.data
    console.log('Departments loaded:', departments.value)
  } catch (error) {
    console.error('Error fetching departments:', error)
    alert('Failed to fetch departments: ' + error.message)
  }
}

const testAPI = async () => {
  console.log('Testing API connection...')
  try {
    const response = await fetch('http://localhost:5000/api/health')
    const data = await response.json()
    console.log('Backend health check:', data)
    alert('Backend is: ' + data.status)
  } catch (error) {
    console.error('Backend connection failed:', error)
    alert('Backend is not running!')
  }
}

onMounted(() => {
  console.log('TestDropdown component mounted')
  fetchDepartments()
})
</script>

<style scoped>
pre {
  max-height: 300px;
  overflow-y: auto;
}
</style>