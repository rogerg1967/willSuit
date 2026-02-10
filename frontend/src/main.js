import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import App from './App.vue'
import './assets/index.css'

// Create Vue app
const app = createApp(App)

// Create Pinia store
const pinia = createPinia()

// Install plugins
app.use(pinia)
app.use(router)

// Global properties
app.config.globalProperties.$API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// Error handler
app.config.errorHandler = (err, vm, info) => {
  console.error('Vue Error:', err, info)
  
  // You could send errors to a logging service here
  if (import.meta.env.PROD) {
    // Send to error reporting service in production
  }
}

// Mount the app
app.mount('#app')
