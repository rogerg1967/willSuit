<template>
  <div id="app" class="min-h-screen bg-gray-50">
    <!-- Navigation Header -->
    <nav class="bg-white shadow-sm border-b border-gray-200">
      <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between h-16">
          <!-- Logo and Title -->
          <div class="flex items-center">
            <div class="flex-shrink-0 flex items-center">
              <svg class="h-8 w-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <h1 class="ml-3 text-xl font-bold text-gray-900">AI Document Analyzer</h1>
            </div>
          </div>
          
          <!-- Navigation Links -->
          <div class="flex items-center space-x-8">
            <router-link
              to="/training"
              :class="linkClass('/training')"
              class="px-3 py-2 rounded-md text-sm font-medium transition-colors"
            >
              Training
            </router-link>
            <!--
            <router-link
              to="/validation"
              :class="linkClass('/validation')"
              class="px-3 py-2 rounded-md text-sm font-medium transition-colors"
            >
              Validation
            </router-link>
            -->
            <router-link
              to="/analysis"
              :class="linkClass('/analysis')"
              class="px-3 py-2 rounded-md text-sm font-medium transition-colors"
            >
              Analysis
            </router-link>
            <router-link
              to="/chat"
              :class="linkClass('/chat')"
              class="px-3 py-2 rounded-md text-sm font-medium transition-colors"
            >
              Chat Context
            </router-link>
            
            <!-- Status Indicator -->
            <div class="flex items-center space-x-2">
              <div
                v-if="trainingCompleted"
                class="flex items-center space-x-1 bg-green-100 text-green-800 px-2 py-1 rounded-full text-xs font-medium"
              >
                <svg class="h-3 w-3" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
                </svg>
                <span>Ready</span>
              </div>
              <div
                v-else
                class="flex items-center space-x-1 bg-yellow-100 text-yellow-800 px-2 py-1 rounded-full text-xs font-medium"
              >
                <svg class="h-3 w-3" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
                </svg>
                <span>Setup Required</span>
              </div>
            </div>
            
            <!-- API Status -->
            <div class="flex items-center space-x-2">
              <div
                :class="apiStatusClass"
                class="w-2 h-2 rounded-full"
              ></div>
              <span class="text-xs text-gray-500">{{ apiStatusText }}</span>
            </div>
          </div>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <main class="flex-1">
      <router-view v-slot="{ Component, route }">
        <transition
          name="fade"
          mode="out-in"
          enter-active-class="transition-opacity duration-300"
          enter-from-class="opacity-0"
          enter-to-class="opacity-100"
          leave-active-class="transition-opacity duration-300"
          leave-from-class="opacity-100"
          leave-to-class="opacity-0"
        >
          <component :is="Component" :key="route.path" />
        </transition>
      </router-view>
    </main>

    <!-- Footer -->
    <footer class="bg-white border-t border-gray-200 mt-12">
      <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div class="flex items-center justify-between">
          <div class="text-sm text-gray-500">
            © 2024 AI Document Analyzer.
          </div>
          <div class="flex items-center space-x-4 text-sm text-gray-500">
            <a href="#" class="hover:text-gray-700 transition-colors">Documentation</a>
            <a href="#" class="hover:text-gray-700 transition-colors">Support</a>
            <a href="#" class="hover:text-gray-700 transition-colors">Privacy</a>
          </div>
        </div>
      </div>
    </footer>

    <!-- Global Loading Overlay -->
    <div
      v-if="isGlobalLoading"
      class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50"
    >
      <div class="bg-white rounded-lg p-6 shadow-lg">
        <LoadingSpinner text="Loading..." size="lg" />
      </div>
    </div>

    <!-- Global Error Toast -->
    <div
      v-if="globalError"
      class="fixed top-4 right-4 bg-red-50 border border-red-200 rounded-lg p-4 shadow-lg z-40 max-w-sm"
    >
      <div class="flex items-start">
        <svg class="h-5 w-5 text-red-400 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
        </svg>
        <div class="ml-3">
          <h3 class="text-sm font-medium text-red-800">Error</h3>
          <p class="text-sm text-red-700 mt-1">{{ globalError }}</p>
          <button
            @click="clearGlobalError"
            class="mt-2 text-sm text-red-600 hover:text-red-500"
          >
            Dismiss
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { useDocumentStore } from './stores/documentStore.js'
import { healthAPI } from './services/api.js'
import LoadingSpinner from './components/LoadingSpinner.vue'

// Stores
const documentStore = useDocumentStore()
const route = useRoute()

// Global state
const isGlobalLoading = ref(false)
const globalError = ref('')
const apiStatus = ref('unknown') // 'connected', 'disconnected', 'unknown'

// Computed properties
const trainingCompleted = computed(() => {
  return documentStore.trainingStatus.completed
})

const apiStatusClass = computed(() => {
  switch (apiStatus.value) {
    case 'connected':
      return 'bg-green-500'
    case 'disconnected':
      return 'bg-red-500'
    default:
      return 'bg-yellow-500'
  }
})

const apiStatusText = computed(() => {
  switch (apiStatus.value) {
    case 'connected':
      return 'Connected'
    case 'disconnected':
      return 'Disconnected'
    default:
      return 'Checking...'
  }
})

// Methods
const linkClass = (path) => {
  const isActive = route.path === path
  return isActive
    ? 'text-blue-600 bg-blue-50'
    : 'text-gray-500 hover:text-gray-700 hover:bg-gray-50'
}

const clearGlobalError = () => {
  globalError.value = ''
}

const checkApiHealth = async () => {
  try {
    await healthAPI.checkHealth()
    apiStatus.value = 'connected'
  } catch (error) {
    apiStatus.value = 'disconnected'
    console.warn('API health check failed:', error)
  }
}

// Initialize app
onMounted(async () => {
  // Check API health
  await checkApiHealth()
  
  // Check training status
  try {
    await documentStore.checkTrainingStatus()
  } catch (error) {
    console.error('Failed to check training status:', error)
  }
  
  // Periodic health checks
  setInterval(checkApiHealth, 30000) // Check every 30 seconds
})

// Global error handler
const handleGlobalError = (error) => {
  globalError.value = error.message || 'An unexpected error occurred'
  console.error('Global error:', error)
}

// Expose for child components
window.addEventListener('unhandledrejection', (event) => {
  handleGlobalError(event.reason)
})

onUnmounted(() => {
  // Cleanup if needed
})
</script>

<style>
/* Global styles */
#app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* Transition styles */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* Custom scrollbar */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* Print styles */
@media print {
  nav,
  footer {
    display: none;
  }
  
  main {
    margin: 0;
    padding: 0;
  }
}
</style>

