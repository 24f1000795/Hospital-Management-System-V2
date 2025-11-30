import axios from 'axios'

const API_URL = 'http://localhost:5000/api'

// Create axios instance
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Add token to requests if it exists
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Auth APIs
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  getProfile: () => api.get('/auth/profile'),
  changePassword: (passwords) => api.post('/auth/change-password', passwords)
}

// Admin APIs
export const adminAPI = {
  getDashboard: () => api.get('/admin/dashboard'),
  getDoctors: (search = '') => api.get(`/admin/doctors?search=${search}`),
  createDoctor: (doctorData) => api.post('/admin/doctors', doctorData),
  updateDoctor: (id, doctorData) => api.put(`/admin/doctors/${id}`, doctorData),
  deleteDoctor: (id) => api.delete(`/admin/doctors/${id}`),
  getPatients: (search = '') => api.get(`/admin/patients?search=${search}`),
  updatePatient: (id, patientData) => api.put(`/admin/patients/${id}`, patientData),
  deletePatient: (id) => api.delete(`/admin/patients/${id}`),
  getAppointments: (status = '') => api.get(`/admin/appointments?status=${status}`),
  getDepartments: () => api.get('/admin/departments'),
  createDepartment: (deptData) => api.post('/admin/departments', deptData)
}

// Doctor APIs
export const doctorAPI = {
  getDashboard: () => api.get('/doctor/dashboard'),
  getAppointments: (status = '') => api.get(`/doctor/appointments?status=${status}`),
  completeAppointment: (id, treatmentData) => api.post(`/doctor/appointments/${id}/complete`, treatmentData),
  cancelAppointment: (id) => api.post(`/doctor/appointments/${id}/cancel`),
  getPatients: () => api.get('/doctor/patients'),
  getPatientHistory: (patientId) => api.get(`/doctor/patients/${patientId}/history`),
  getAvailability: () => api.get('/doctor/availability'),
  setAvailability: (availability) => api.post('/doctor/availability', availability)
}

// Patient APIs
export const patientAPI = {
  getDashboard: () => api.get('/patient/dashboard'),
  updateProfile: (profileData) => api.put('/patient/profile', profileData),
  getDepartments: () => api.get('/patient/departments'),
  searchDoctors: (search = '', departmentId = '') => {
    let url = '/patient/doctors?'
    if (search) url += `search=${search}&`
    if (departmentId) url += `department_id=${departmentId}`
    return api.get(url)
  },
  getDoctorAvailability: (doctorId) => api.get(`/patient/doctors/${doctorId}/availability`),
  bookAppointment: (appointmentData) => api.post('/patient/appointments', appointmentData),
  getAppointments: (status = '') => api.get(`/patient/appointments?status=${status}`),
  cancelAppointment: (id) => api.delete(`/patient/appointments/${id}`),
  rescheduleAppointment: (id, appointmentData) => api.put(`/patient/appointments/${id}`, appointmentData),
  getTreatmentHistory: () => api.get('/patient/treatment-history'),
  exportTreatments: () => api.get('/patient/export-treatments', { responseType: 'blob' })
}

export default api