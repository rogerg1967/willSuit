<template>
  <div class="training-view min-h-screen bg-gray-50 py-8">
    <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
      <!-- Header -->
      <div class="text-center mb-8">
        <h1 class="text-3xl font-bold text-gray-900 mb-4">AI Training Setup</h1>
        <p class="text-lg text-gray-600 max-w-3xl mx-auto">
          Train your AI analyzer by uploading three key documents: a sample document, reference Q&A, and question templates.
        </p>
      </div>

      <!-- Training Steps Overview -->
      <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-8">
        <h2 class="text-xl font-semibold text-gray-900 mb-4">Training Process</h2>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div class="flex items-start space-x-3">
            <div class="flex-shrink-0">
              <div :class="getStepClass(1)" class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium">
                1
              </div>
            </div>
            <div>
              <h3 class="font-medium text-gray-900">Sample Document</h3>
              <p class="text-sm text-gray-600">Upload a representative PDF document for analysis training</p>
            </div>
          </div>
          
          <div class="flex items-start space-x-3">
            <div class="flex-shrink-0">
              <div :class="getStepClass(2)" class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium">
                2
              </div>
            </div>
            <div>
              <h3 class="font-medium text-gray-900">Reference Q&A</h3>
              <p class="text-sm text-gray-600">Provide example questions and ideal answers to train AI style</p>
            </div>
          </div>
          
          <div class="flex items-start space-x-3">
            <div class="flex-shrink-0">
              <div :class="getStepClass(3)" class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium">
                3
              </div>
            </div>
            <div>
              <h3 class="font-medium text-gray-900">Question Template</h3>
              <p class="text-sm text-gray-600">Define the specific questions to ask for document analysis</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Training Status Alert -->
      <div v-if="trainingStatus.completed" class="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
        <div class="flex items-center">
          <svg class="h-5 w-5 text-green-400" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
          </svg>
          <div class="ml-3">
            <h3 class="text-sm font-medium text-green-800">Training Complete!</h3>
            <p class="text-sm text-green-700 mt-1">
              Your AI analyzer is ready. You can now proceed to document analysis.
            </p>
            <div class="mt-3">
              <router-link
                to="/validation"
                class="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-green-800 bg-green-100 hover:bg-green-200 transition-colors"
              >
                Proceed to Validation
                <svg class="ml-2 h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                </svg>
              </router-link>
            </div>
          </div>
        </div>
      </div>

      <!-- Error Display -->
      <div v-if="hasErrors" class="mb-6">
        <div v-for="error in errors" :key="error.id" class="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
          <div class="flex items-start">
            <svg class="h-5 w-5 text-red-400 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
            </svg>
            <div class="ml-3">
              <h3 class="text-sm font-medium text-red-800">Training Error</h3>
              <p class="text-sm text-red-700 mt-1">{{ error.message }}</p>
              <button
                @click="removeError(error.id)"
                class="mt-2 text-sm text-red-600 hover:text-red-500"
              >
                Dismiss
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Document Upload Sections -->
      <div class="space-y-6 mb-8">
        <!-- Sample Document Upload -->
        <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div class="flex items-center justify-between mb-4">
            <div>
              <h3 class="text-lg font-medium text-gray-900">1. Sample Document</h3>
              <p class="text-sm text-gray-600">Upload a PDF document that represents the type of content you want to analyze</p>
            </div>
            <div v-if="uploadStatus.sample === 'completed'" class="text-green-600">
              <svg class="h-6 w-6" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
            </div>
          </div>
          
          <DocumentUpload
            v-model="sampleFile"
            document-type="sample"
            upload-text="Upload Sample Document"
            subtitle="Select a representative PDF document for training"
            :progress="uploadProgress.sample"
            :is-uploading="uploadStatus.sample === 'uploading'"
            :show-success="uploadStatus.sample === 'completed'"
            success-message="Sample document uploaded successfully!"
            :disabled="isProcessing"
            @file-selected="(file) => handleDocumentUpload(file, 'sample')"
            @file-removed="() => removeDocument('sample')"
          />
        </div>

        <!-- Reference Q&A Upload -->
        <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div class="flex items-center justify-between mb-4">
            <div>
              <h3 class="text-lg font-medium text-gray-900">2. Reference Q&A Document</h3>
              <p class="text-sm text-gray-600">Upload a PDF with example questions and ideal answers to train the AI's response style</p>
            </div>
            <div v-if="uploadStatus.reference === 'completed'" class="text-green-600">
              <svg class="h-6 w-6" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
            </div>
          </div>
          
          <DocumentUpload
            v-model="referenceFile"
            document-type="reference"
            upload-text="Upload Reference Q&A"
            subtitle="Select a PDF with example questions and answers"
            :progress="uploadProgress.reference"
            :is-uploading="uploadStatus.reference === 'uploading'"
            :show-success="uploadStatus.reference === 'completed'"
            success-message="Reference Q&A uploaded successfully!"
            :disabled="isProcessing"
            @file-selected="(file) => handleDocumentUpload(file, 'reference')"
            @file-removed="() => removeDocument('reference')"
          />
        </div>

        <!-- Template Questions Upload -->
        <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div class="flex items-center justify-between mb-4">
            <div>
              <h3 class="text-lg font-medium text-gray-900">3. Question Template</h3>
              <p class="text-sm text-gray-600">Upload a PDF with the specific questions to ask when analyzing documents</p>
            </div>
            <div v-if="uploadStatus.template === 'completed'" class="text-green-600">
              <svg class="h-6 w-6" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
            </div>
          </div>
          
          <DocumentUpload
            v-model="templateFile"
            document-type="template"
            upload-text="Upload Question Template"
            subtitle="Select a PDF with template questions for analysis"
            :progress="uploadProgress.template"
            :is-uploading="uploadStatus.template === 'uploading'"
            :show-success="uploadStatus.template === 'completed'"
            success-message="Question template uploaded successfully!"
            :disabled="isProcessing"
            @file-selected="(file) => handleDocumentUpload(file, 'template')"
            @file-removed="() => removeDocument('template')"
          />
        </div>
      </div>

      <!-- Overall Progress -->
      <div v-if="isUploading || isProcessing" class="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-6">
        <h3 class="text-lg font-medium text-gray-900 mb-4">
          {{ isProcessing ? 'Processing Training Data' : 'Upload Progress' }}
        </h3>
        
        <div class="mb-4">
          <div class="flex justify-between text-sm text-gray-600 mb-2">
            <span>{{ progressMessage }}</span>
            <span>{{ Math.round(totalProgress) }}%</span>
          </div>
          <div class="w-full bg-gray-200 rounded-full h-3">
            <div
              class="h-3 bg-blue-500 rounded-full transition-all duration-300"
              :style="{ width: `${totalProgress}%` }"
            ></div>
          </div>
        </div>
        
        <div class="flex items-center space-x-3 text-sm">
          <LoadingSpinner size="sm" color="blue" />
          <span class="text-gray-700">{{ currentActivity }}</span>
        </div>
      </div>

      <!-- Action Buttons -->
      <div class="flex items-center justify-between">
        <button
          @click="showResetConfirmation"
          :disabled="isProcessing || isUploading || isResetting"
          class="inline-flex items-center px-4 py-3 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          <svg class="h-4 w-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
          {{ isResetting ? 'Resetting...' : 'Reset Training' }}
        </button>
        
        <div class="flex items-center space-x-3">
          <button
            @click="uploadAllDocuments"
            :disabled="!canStartTraining || isProcessing || isUploading"
            class="inline-flex items-center px-4 py-2 text-base font-medium text-white bg-blue-600 border border-transparent rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            <svg v-if="isProcessing" class="animate-spin h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <LoadingSpinner v-else-if="isUploading" size="sm" color="white" inline class="mr-2" />
            {{ buttonText }}
          </button>
          
          <router-link
            v-if="trainingStatus.completed"
            to="/validation"
            class="inline-flex items-center px-4 py-2 text-base font-medium text-white bg-green-600 border border-transparent rounded-md hover:bg-green-700 transition-colors"
          >
            Proceed to Validation
            <svg class="ml-2 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
            </svg>
          </router-link>
        </div>
      </div>
    </div>

    <!-- Reset Confirmation Dialog -->
    <ConfirmationDialog
      :isVisible="showResetDialog"
      title="Reset Training Data"
      message="Choose how you want to reset the training data:"
      details="Soft reset keeps database records for audit purposes. Hard reset completely removes all data from the database."
      confirm-text="Hard Reset (Complete)"
      cancel-text="Cancel"
      type="danger"
      :is-loading="isResetting"
      @confirm="confirmHardReset"
      @cancel="cancelReset"
      @close="cancelReset"
    >
      <template #custom-actions>
        <div class="flex items-center justify-between space-x-3">
          <button
            @click="confirmSoftReset"
            :disabled="isResetting"
            class="inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            <svg class="h-4 w-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            Soft Reset
          </button>
          <button
            @click="cancelReset"
            :disabled="isResetting"
            class="inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            Cancel
          </button>
          <button
            @click="confirmHardReset"
            :disabled="isResetting"
            class="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-red-600 hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            <svg v-if="isResetting" class="animate-spin h-4 w-4 mr-2" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            Hard Reset (Complete)
          </button>
        </div>
      </template>
    </ConfirmationDialog>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useDocumentStore } from '../stores/documentStore.js'
import DocumentUpload from '../components/DocumentUpload.vue'
import LoadingSpinner from '../components/LoadingSpinner.vue'
import ConfirmationDialog from '../components/ConfirmationDialog.vue'

// Store
const documentStore = useDocumentStore()

// File refs
const sampleFile = ref(null)
const referenceFile = ref(null)
const templateFile = ref(null)

// Local state
const currentActivity = ref('')
const showResetDialog = ref(false)
const isResetting = ref(false)

// Computed properties from store
const trainingDocuments = computed(() => documentStore.trainingDocuments)
const uploadProgress = computed(() => documentStore.uploadProgress)
const uploadStatus = computed(() => documentStore.uploadStatus)
const trainingStatus = computed(() => documentStore.trainingStatus)
const isUploading = computed(() => documentStore.isUploading)
const isProcessing = computed(() => documentStore.isProcessing)
const errors = computed(() => documentStore.errors)
const hasErrors = computed(() => documentStore.hasErrors)
const canStartTraining = computed(() => documentStore.canStartTraining)

const totalProgress = computed(() => {
  if (isProcessing.value) {
    return trainingStatus.value.progress
  }
  return documentStore.totalUploadProgress
})

const progressMessage = computed(() => {
  if (isProcessing.value) {
    return trainingStatus.value.message || 'Processing training data...'
  }
  if (isUploading.value) {
    return 'Uploading documents...'
  }
  return 'Ready to upload'
})

const buttonText = computed(() => {
  if (isProcessing.value) return 'Processing...'
  if (isUploading.value) return 'Uploading...'
  if (trainingStatus.value.completed) return 'Retrain'
  return 'Start Training'
})

// Methods
const getStepClass = (step) => {
  const documentTypes = ['sample', 'reference', 'template']
  const type = documentTypes[step - 1]
  const status = uploadStatus.value[type]
  
  if (status === 'completed') {
    return 'bg-green-100 text-green-600'
  } else if (status === 'uploading') {
    return 'bg-blue-100 text-blue-600'
  } else if (status === 'error') {
    return 'bg-red-100 text-red-600'
  } else {
    return 'bg-gray-100 text-gray-600'
  }
}

const handleDocumentUpload = async (file, documentType) => {
  try {
    currentActivity.value = `Uploading ${documentType} document...`
    await documentStore.uploadDocument(file, documentType)
    currentActivity.value = `${documentType} document uploaded successfully`
  } catch (error) {
    console.error(`Failed to upload ${documentType}:`, error)
    currentActivity.value = `Failed to upload ${documentType} document`
  }
}

const removeDocument = (documentType) => {
  documentStore.removeDocument(documentType)
  
  // Clear the corresponding file ref
  if (documentType === 'sample') sampleFile.value = null
  if (documentType === 'reference') referenceFile.value = null
  if (documentType === 'template') templateFile.value = null
}

const uploadAllDocuments = async () => {
  if (!canStartTraining.value) return
  
  try {
    currentActivity.value = 'Starting training process...'
    
    await documentStore.uploadAllDocuments(
      sampleFile.value,
      referenceFile.value,
      templateFile.value
    )
    
    currentActivity.value = 'Training completed successfully!'
    
  } catch (error) {
    console.error('Training failed:', error)
    currentActivity.value = 'Training failed'
  }
}

const showResetConfirmation = () => {
  showResetDialog.value = true
}

const cancelReset = () => {
  showResetDialog.value = false
}

const confirmSoftReset = async () => {
  try {
    isResetting.value = true
    currentActivity.value = 'Resetting training data (soft reset)...'
    
    await documentStore.resetTrainingData()
    
    // Clear file refs
    sampleFile.value = null
    referenceFile.value = null
    templateFile.value = null
    currentActivity.value = 'Training data reset successfully (soft reset)'
    
    showResetDialog.value = false
    
    // Clear activity message after a short delay
    setTimeout(() => {
      currentActivity.value = 'Upload documents to begin training'
    }, 2000)
    
  } catch (error) {
    console.error('Soft reset failed:', error)
    currentActivity.value = 'Soft reset failed'
  } finally {
    isResetting.value = false
  }
}

const confirmHardReset = async () => {
  try {
    isResetting.value = true
    currentActivity.value = 'Completely clearing all training data (hard reset)...'
    
    // Use API directly (store methods not loading properly due to hot-reload issue)
    console.log('Calling hard reset API directly...')
    const { trainingAPI } = await import('../services/api.js')
    const response = await trainingAPI.hardResetTraining()
    
    // Reset local store state manually
    documentStore.reset()
    
    console.log('Hard reset successful:', response.message)
    
    // Clear file refs
    sampleFile.value = null
    referenceFile.value = null
    templateFile.value = null
    currentActivity.value = 'All training data cleared successfully (hard reset)'
    
    showResetDialog.value = false
    
    // Clear activity message after a short delay
    setTimeout(() => {
      currentActivity.value = 'Upload documents to begin training'
    }, 2000)
    
  } catch (error) {
    console.error('Hard reset failed:', error)
    currentActivity.value = 'Hard reset failed'
  } finally {
    isResetting.value = false
  }
}

const removeError = (errorId) => {
  documentStore.removeError(errorId)
}

// Watch for file changes to update store
watch([sampleFile, referenceFile, templateFile], ([sample, reference, template]) => {
  // Update store with current files if they exist
  if (sample && !trainingDocuments.value.sample) {
    trainingDocuments.value.sample = sample
  }
  if (reference && !trainingDocuments.value.reference) {
    trainingDocuments.value.reference = reference
  }
  if (template && !trainingDocuments.value.template) {
    trainingDocuments.value.template = template
  }
})

// Initialize on mount
onMounted(() => {
  // Check existing training status
  documentStore.checkTrainingStatus()
  
  // Set initial activity message
  if (trainingStatus.value.completed) {
    currentActivity.value = 'Training completed - ready for analysis'
  } else {
    currentActivity.value = 'Upload documents to begin training'
  }
})
</script>

<style scoped>
.training-view {
  @apply min-h-screen;
}

/* Smooth transitions */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* Custom progress animation */
@keyframes progress {
  0% {
    width: 0%;
  }
  100% {
    width: var(--progress-width);
  }
}

.progress-bar {
  animation: progress 0.5s ease-out;
}
</style> 