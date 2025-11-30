import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../views/HomePage.vue')
    },
    {
      path: '/test-dropdown',
      name: 'test-dropdown',
      component: () => import('../views/TestDropdown.vue')
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginPage.vue')
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('../views/RegisterPage.vue')
    },
    // Admin Routes
    {
      path: '/admin/dashboard',
      name: 'admin-dashboard',
      component: () => import('../views/admin/DashboardView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/doctors',
      name: 'admin-doctors',
      component: () => import('../views/admin/DoctorsView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/patients',
      name: 'admin-patients',
      component: () => import('../views/admin/PatientsView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/appointments',
      name: 'admin-appointments',
      component: () => import('../views/admin/AppointmentsView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    // Doctor Routes
    {
      path: '/doctor/dashboard',
      name: 'doctor-dashboard',
      component: () => import('../views/doctor/DashboardView.vue'),
      meta: { requiresAuth: true, role: 'doctor' }
    },
    {
      path: '/doctor/appointments',
      name: 'doctor-appointments',
      component: () => import('../views/doctor/AppointmentsView.vue'),
      meta: { requiresAuth: true, role: 'doctor' }
    },
    {
      path: '/doctor/patients',
      name: 'doctor-patients',
      component: () => import('../views/doctor/PatientsView.vue'),
      meta: { requiresAuth: true, role: 'doctor' }
    },
    {
      path: '/doctor/availability',
      name: 'doctor-availability',
      component: () => import('../views/doctor/AvailabilityView.vue'),
      meta: { requiresAuth: true, role: 'doctor' }
    },
    // Patient Routes
    {
      path: '/patient/dashboard',
      name: 'patient-dashboard',
      component: () => import('../views/patient/DashboardView.vue'),
      meta: { requiresAuth: true, role: 'patient' }
    },
    {
      path: '/patient/doctors',
      name: 'patient-doctors',
      component: () => import('../views/patient/DoctorsView.vue'),
      meta: { requiresAuth: true, role: 'patient' }
    },
    {
      path: '/patient/appointments',
      name: 'patient-appointments',
      component: () => import('../views/patient/AppointmentsView.vue'),
      meta: { requiresAuth: true, role: 'patient' }
    },
    {
      path: '/patient/profile',
      name: 'patient-profile',
      component: () => import('../views/patient/ProfileView.vue'),
      meta: { requiresAuth: true, role: 'patient' }
    },
    {
      path: '/patient/history',
      name: 'patient-history',
      component: () => import('../views/patient/HistoryView.vue'),
      meta: { requiresAuth: true, role: 'patient' }
    }
  ]
})

// Navigation guard
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAuth) {
    if (!authStore.isAuthenticated) {
      next('/login')
    } else if (to.meta.role && authStore.user?.role !== to.meta.role) {
      // Redirect to appropriate dashboard if role doesn't match
      next(`/${authStore.user.role}/dashboard`)
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router