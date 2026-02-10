<template>
  <div
    v-if="isVisible"
    class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50"
    @click.self="closeDialog"
  >
    <div class="bg-white rounded-lg shadow-lg max-w-md w-full mx-4 p-6">
      <!-- Header -->
      <div class="flex items-center mb-4">
        <div class="flex-shrink-0">
          <svg 
            :class="iconColorClass"
            class="h-6 w-6" 
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
          >
            <path 
              stroke-linecap="round" 
              stroke-linejoin="round" 
              stroke-width="2" 
              :d="iconPath" 
            />
          </svg>
        </div>
        <h3 class="ml-3 text-lg font-medium text-gray-900">
          {{ title }}
        </h3>
      </div>

      <!-- Content -->
      <div class="mb-6">
        <p class="text-sm text-gray-600">
          {{ message }}
        </p>
        <div v-if="details" class="mt-3 text-xs text-gray-500">
          {{ details }}
        </div>
      </div>

      <!-- Actions -->
      <div class="flex items-center justify-end space-x-3">
        <button
          @click="closeDialog"
          :disabled="isLoading"
          class="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {{ cancelText }}
        </button>
        <button
          @click="confirmAction"
          :disabled="isLoading"
          :class="confirmButtonClass"
          class="px-4 py-2 text-sm font-medium rounded-md disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center"
        >
          <svg
            v-if="isLoading"
            class="animate-spin h-4 w-4 mr-2"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          {{ confirmText }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  isVisible: {
    type: Boolean,
    default: false
  },
  title: {
    type: String,
    default: 'Confirm Action'
  },
  message: {
    type: String,
    required: true
  },
  details: {
    type: String,
    default: ''
  },
  confirmText: {
    type: String,
    default: 'Confirm'
  },
  cancelText: {
    type: String,
    default: 'Cancel'
  },
  type: {
    type: String,
    default: 'warning',
    validator: (value) => ['warning', 'danger', 'info'].includes(value)
  },
  isLoading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['confirm', 'cancel', 'close'])

// Computed properties based on dialog type
const iconColorClass = computed(() => {
  switch (props.type) {
    case 'danger':
      return 'text-red-500'
    case 'info':
      return 'text-blue-500'
    default:
      return 'text-orange-500'
  }
})

const iconPath = computed(() => {
  switch (props.type) {
    case 'danger':
      return 'M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z'
    case 'info':
      return 'M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z'
    default:
      return 'M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z'
  }
})

const confirmButtonClass = computed(() => {
  const baseClasses = 'text-white border border-transparent'
  switch (props.type) {
    case 'danger':
      return `${baseClasses} bg-red-600 hover:bg-red-700`
    case 'info':
      return `${baseClasses} bg-blue-600 hover:bg-blue-700`
    default:
      return `${baseClasses} bg-orange-600 hover:bg-orange-700`
  }
})

// Methods
const confirmAction = () => {
  emit('confirm')
}

const closeDialog = () => {
  if (!props.isLoading) {
    emit('cancel')
    emit('close')
  }
}

// Handle escape key
const handleKeydown = (event) => {
  if (event.key === 'Escape' && !props.isLoading) {
    closeDialog()
  }
}

// Add event listener for escape key when dialog is visible
import { watch, onMounted, onUnmounted } from 'vue'

onMounted(() => {
  document.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  document.removeEventListener('keydown', handleKeydown)
})
</script>

<style scoped>
/* Smooth transitions */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* Prevent body scroll when dialog is open */
.dialog-open {
  overflow: hidden;
}
</style> 