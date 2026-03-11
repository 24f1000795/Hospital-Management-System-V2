<template>
  <div class="home-page">
    <div class="hero-section">
      <div class="container">
        <div class="row align-items-center min-vh-100">
          <div class="col-lg-6">
            <h1 class="display-3 fw-bold mb-4">
              Welcome to <span class="text-primary">Hospital Management System</span>
            </h1>
            <p class="lead mb-4">
              Streamline your healthcare experience with our comprehensive hospital management solution.
              Book appointments, manage medical records, and connect with healthcare professionals seamlessly.
            </p>
            <div class="d-flex gap-3">
              <template v-if="!authStore.isAuthenticated">
                <router-link to="/login" class="btn btn-primary btn-lg">
                  <i class="bi bi-box-arrow-in-right"></i> Login
                </router-link>
                <router-link to="/register" class="btn btn-outline-primary btn-lg">
                  <i class="bi bi-person-plus"></i> Register as Patient
                </router-link>
              </template>
              <template v-else>
                <router-link :to="`/${authStore.userRole}/dashboard`" class="btn btn-primary btn-lg">
                  <i class="bi bi-speedometer2"></i> Go to Dashboard
                </router-link>
              </template>
            </div>
          </div>
          <div class="col-lg-6">
            <img src="/images/hero.png" 
                 alt="Hospital" 
                 class="img-fluid rounded shadow-lg">
          </div>
        </div>
      </div>
    </div>

    <div class="features-section py-5 bg-light">
      <div class="container">
        <h2 class="text-center mb-5">Our Features</h2>
        <div class="row g-4">
          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="feature-icon mb-3">
                  <i class="bi bi-calendar-check text-primary" style="font-size: 3rem;"></i>
                </div>
                <h4>Easy Appointment Booking</h4>
                <p class="text-muted">
                  Book appointments with your preferred doctors at your convenience. 
                  View available slots and choose the best time.
                </p>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="feature-icon mb-3">
                  <i class="bi bi-file-medical text-success" style="font-size: 3rem;"></i>
                </div>
                <h4>Medical Records</h4>
                <p class="text-muted">
                  Access your complete medical history, prescriptions, and treatment records 
                  anytime, anywhere.
                </p>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card h-100 border-0 shadow-sm">
              <div class="card-body text-center p-4">
                <div class="feature-icon mb-3">
                  <i class="bi bi-people text-info" style="font-size: 3rem;"></i>
                </div>
                <h4>Expert Doctors</h4>
                <p class="text-muted">
                  Connect with experienced healthcare professionals across various 
                  specializations.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="cta-section py-5">
      <div class="container text-center">
        <h2 class="mb-4">Ready to Get Started?</h2>
        <p class="lead mb-4">Join thousands of patients who trust our healthcare management system.</p>
        <template v-if="!authStore.isAuthenticated">
          <router-link to="/register" class="btn btn-primary btn-lg">
            Register Now <i class="bi bi-arrow-right"></i>
          </router-link>
        </template>
        <template v-else>
          <router-link :to="`/${authStore.userRole}/dashboard`" class="btn btn-primary btn-lg">
            Go to Dashboard <i class="bi bi-arrow-right"></i>
          </router-link>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()
</script>

<style scoped>
.home-page {
  min-height: 100vh;
}

.hero-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.hero-section h1 {
  animation: fadeInUp 1s ease-out;
}

.hero-section p {
  animation: fadeInUp 1s ease-out 0.2s both;
}

.hero-section .btn {
  animation: fadeInUp 1s ease-out 0.4s both;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.features-section .card {
  transition: transform 0.3s ease;
}

.features-section .card:hover {
  transform: translateY(-10px);
}

.cta-section {
  background-color: #f8f9fa;
}
</style>