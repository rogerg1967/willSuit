<template>
  <div class="document-upload" :class="containerClass">
    <!-- Upload Area -->
    <div
      ref="dropZone"
      @drop="handleDrop"
      @dragover="handleDragOver"
      @dragleave="handleDragLeave"
      @dragenter="handleDragEnter"
      @click="triggerFileInput"
      :class="dropZoneClass"
      class="relative border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all duration-200 hover:border-blue-400 hover:bg-blue-50"
    >
      <!-- File Input -->
      <input
        ref="fileInput"
        type="file"
        accept=".pdf,application/pdf"
        @change="handleFileSelect"
        class="hidden"
        :multiple="false"
      >
      
      <!-- Upload Icon -->
      <div class="mb-4">
        <svg
          class="mx-auto h-12 w-12 text-gray-400"
          stroke="currentColor"
          fill="none"
          viewBox="0 0 48 48"
        >
          <path
            d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </svg>
      </div>
      
      <!-- Upload Text -->
      <div class="text-gray-600">
        <p class="text-lg font-medium mb-2">
          {{ uploadText }}
        </p>
        <p class="text-sm text-gray-500">
          {{ subtitle }}
        </p>
        <p class="text-xs text-gray-400 mt-2">
          PDF files only, max {{ maxSizeMB }}MB
        </p>
      </div>
      
      <!-- Loading Overlay -->
      <div
        v-if="isUploading"
        class="absolute inset-0 bg-white bg-opacity-90 flex items-center justify-center rounded-lg"
      >
        <LoadingSpinner :text="loadingText" size="lg" />
      </div>
    </div>
    
    <!-- Progress Bar -->
    <div v-if="showProgress && progress > 0" class="mt-4">
      <div class="flex justify-between text-sm text-gray-600 mb-1">
        <span>{{ progressText }}</span>
        <span>{{ progress }}%</span>
      </div>
      <div class="w-full bg-gray-200 rounded-full h-2">
        <div
          class="h-2 rounded-full transition-all duration-300"
          :class="progressBarClass"
          :style="{ width: `${progress}%` }"
        ></div>
      </div>
    </div>
    
    <!-- File Info -->
    <div v-if="selectedFile && !isUploading" class="mt-4 p-4 bg-gray-50 rounded-lg">
      <div class="flex items-center justify-between">
        <div class="flex items-center space-x-3">
          <!-- PDF Icon -->
          <div class="flex-shrink-0">
            <svg class="h-8 w-8 text-red-500" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4zm2 6a1 1 0 011-1h6a1 1 0 110 2H7a1 1 0 01-1-1zm1 3a1 1 0 100 2h6a1 1 0 100-2H7z" clip-rule="evenodd" />
            </svg>
          </div>
          
          <!-- File Details -->
          <div>
            <p class="text-sm font-medium text-gray-900">{{ selectedFile.name }}</p>
            <p class="text-xs text-gray-500">{{ formatFileSize(selectedFile.size) }}</p>
          </div>
        </div>
        
        <!-- Remove Button -->
        <button
          @click="removeFile"
          class="flex-shrink-0 text-gray-400 hover:text-red-500 transition-colors"
        >
          <svg class="h-5 w-5" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
          </svg>
        </button>
      </div>
    </div>
    
    <!-- Validation Errors -->
    <div v-if="validationErrors.length > 0" class="mt-4">
      <div class="bg-red-50 border border-red-200 rounded-md p-3">
        <div class="flex">
          <svg class="h-5 w-5 text-red-400" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
          </svg>
          <div class="ml-3">
            <h3 class="text-sm font-medium text-red-800">
              Upload Error{{ validationErrors.length > 1 ? 's' : '' }}
            </h3>
            <div class="mt-2 text-sm text-red-700">
              <ul class="list-disc list-inside space-y-1">
                <li v-for="error in validationErrors" :key="error">{{ error }}</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Success Message -->
    <div v-if="showSuccess" class="mt-4">
      <div class="bg-green-50 border border-green-200 rounded-md p-3">
        <div class="flex">
          <svg class="h-5 w-5 text-green-400" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
          </svg>
          <div class="ml-3">
            <p class="text-sm font-medium text-green-800">{{ successMessage }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { formatFileSize } from '../utils/fileHelpers.js'
import LoadingSpinner from './LoadingSpinner.vue'

const props = defineProps({
  modelValue: {
    type: File,
    default: null
  },
  documentType: {
    type: String,
    required: true
  },
  uploadText: {
    type: String,
    default: 'Click to upload or drag and drop'
  },
  subtitle: {
    type: String,
    default: 'Upload your PDF document'
  },
  maxSizeMB: {
    type: Number,
    default: 10
  },
  progress: {
    type: Number,
    default: 0
  },
  isUploading: {
    type: Boolean,
    default: false
  },
  showProgress: {
    type: Boolean,
    default: true
  },
  showSuccess: {
    type: Boolean,
    default: false
  },
  successMessage: {
    type: String,
    default: 'File uploaded successfully!'
  },
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue', 'file-selected', 'file-removed', 'validation-error'])

// Refs
const dropZone = ref(null)
const fileInput = ref(null)
const selectedFile = ref(props.modelValue)
const isDragOver = ref(false)
const validationErrors = ref([])

// Computed
const containerClass = computed(() => ({
  'opacity-50 cursor-not-allowed': props.disabled
}))

const dropZoneClass = computed(() => ({
  'border-blue-500 bg-blue-50': isDragOver.value && !props.disabled,
  'border-green-500 bg-green-50': props.showSuccess,
  'border-red-500 bg-red-50': validationErrors.value.length > 0,
  'border-gray-300 bg-gray-50': props.disabled
}))

const progressBarClass = computed(() => {
  if (props.progress === 100) return 'bg-green-500'
  if (validationErrors.value.length > 0) return 'bg-red-500'
  return 'bg-blue-500'
})

const loadingText = computed(() => {
  if (props.progress > 0) return `Uploading ${props.documentType}... ${props.progress}%`
  return `Processing ${props.documentType}...`
})

const progressText = computed(() => {
  if (props.progress === 100) return 'Upload complete'
  return `Uploading ${props.documentType}`
})

// Watch for prop changes
watch(() => props.modelValue, (newFile) => {
  selectedFile.value = newFile
})

// Methods
const validateFile = (file) => {
  const errors = []
  
  if (!file) {
    errors.push('No file selected')
    return errors
  }
  
  // Check file type
  if (!file.name.toLowerCase().endsWith('.pdf')) {
    errors.push('File must be a PDF document')
  }
  
  if (file.type && file.type !== 'application/pdf') {
    errors.push('File type must be application/pdf')
  }
  
  // Check file size
  const maxSizeBytes = props.maxSizeMB * 1024 * 1024
  if (file.size > maxSizeBytes) {
    errors.push(`File size must be less than ${props.maxSizeMB}MB`)
  }
  
  // Check minimum file size
  if (file.size < 1024) {
    errors.push('File appears to be too small')
  }
  
  return errors
}

const processFile = (file) => {
  if (props.disabled) return
  
  const errors = validateFile(file)
  validationErrors.value = errors
  
  if (errors.length === 0) {
    selectedFile.value = file
    emit('update:modelValue', file)
    emit('file-selected', file)
  } else {
    emit('validation-error', errors)
  }
}

const triggerFileInput = () => {
  if (!props.disabled && !props.isUploading) {
    fileInput.value?.click()
  }
}

const handleFileSelect = (event) => {
  const file = event.target.files?.[0]
  if (file) {
    processFile(file)
  }
}

const handleDrop = (event) => {
  event.preventDefault()
  isDragOver.value = false
  
  if (props.disabled) return
  
  const files = event.dataTransfer?.files
  if (files && files.length > 0) {
    processFile(files[0])
  }
}

const handleDragOver = (event) => {
  event.preventDefault()
  if (!props.disabled) {
    isDragOver.value = true
  }
}

const handleDragLeave = (event) => {
  event.preventDefault()
  // Only set to false if we're leaving the drop zone itself
  if (!dropZone.value?.contains(event.relatedTarget)) {
    isDragOver.value = false
  }
}

const handleDragEnter = (event) => {
  event.preventDefault()
  if (!props.disabled) {
    isDragOver.value = true
  }
}

const removeFile = () => {
  selectedFile.value = null
  validationErrors.value = []
  if (fileInput.value) {
    fileInput.value.value = ''
  }
  emit('update:modelValue', null)
  emit('file-removed')
}

// Expose methods for parent components
defineExpose({
  removeFile,
  triggerFileInput
})
</script>

<style scoped>
.document-upload {
  @apply w-full;
}

/* Custom drag and drop styles */
.drop-zone-active {
  @apply border-blue-500 bg-blue-50;
}

.drop-zone-success {
  @apply border-green-500 bg-green-50;
}

.drop-zone-error {
  @apply border-red-500 bg-red-50;
}
</style> 