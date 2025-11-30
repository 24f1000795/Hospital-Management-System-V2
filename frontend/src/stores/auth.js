import { defineStore } from 'pinia'
import { authAPI } from '@/services/api'
import router from '@/router'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    profile: null,
    token: localStorage.getItem('token') || null,
    isAuthenticated: !!localStorage.getItem('token')
  }),

  getters: {
    isAdmin: (state) => state.user?.role === 'admin',
    isDoctor: (state) => state.user?.role === 'doctor',
    isPatient: (state) => state.user?.role === 'patient',
    userName: (state) => state.user?.username || '',
    userRole: (state) => state.user?.role || ''
  },

  actions: {
    async login(credentials) {
      try {
        const response = await authAPI.login(credentials)
        this.token = response.data.access_token
        this.user = response.data.user
        this.profile = response.data.profile
        this.isAuthenticated = true

        // Store token in localStorage
        localStorage.setItem('token', this.token)
        localStorage.setItem('user', JSON.stringify(this.user))
        localStorage.setItem('profile', JSON.stringify(this.profile))

        // Redirect based on role
        if (this.user.role === 'admin') {
          router.push('/admin/dashboard')
        } else if (this.user.role === 'doctor') {
          router.push('/doctor/dashboard')
        } else if (this.user.role === 'patient') {
          router.push('/patient/dashboard')
        }

        return response.data
      } catch (error) {
        throw error.response?.data?.error || 'Login failed'
      }
    },

    async register(userData) {
      try {
        const response = await authAPI.register(userData)
        return response.data
      } catch (error) {
        throw error.response?.data?.error || 'Registration failed'
      }
    },

    async loadUserFromStorage() {
      const token = localStorage.getItem('token')
      const user = localStorage.getItem('user')
      const profile = localStorage.getItem('profile')

      if (token && user) {
        this.token = token
        this.user = JSON.parse(user)
        this.profile = profile ? JSON.parse(profile) : null
        this.isAuthenticated = true
      }
    },

    async fetchProfile() {
      try {
        const response = await authAPI.getProfile()
        this.user = response.data.user
        this.profile = response.data.profile
        localStorage.setItem('user', JSON.stringify(this.user))
        localStorage.setItem('profile', JSON.stringify(this.profile))
      } catch (error) {
        console.error('Failed to fetch profile:', error)
      }
    },

    logout() {
      this.user = null
      this.profile = null
      this.token = null
      this.isAuthenticated = false

      localStorage.removeItem('token')
      localStorage.removeItem('user')
      localStorage.removeItem('profile')

      router.push('/login')
    }
  }
})