<template>
  <div class="document-analyzer">
    <!-- Analysis Header -->
    <div class="bg-white border border-gray-200 rounded-lg p-6 mb-6 shadow-sm">
      <div class="flex items-center justify-between mb-4">
        <div>
          <h2 class="text-2xl font-bold text-gray-900">Document Analysis</h2>
          <p class="text-gray-600 mt-1">
            Upload a document to analyze with AI-powered question answering
          </p>
        </div>
        
        <!-- Training Status Badge -->
        <div v-if="trainingCompleted" class="flex items-center space-x-2">
          <div class="flex items-center space-x-2 bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm font-medium">
            <svg class="h-4 w-4" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
            </svg>
            <span>Training Complete</span>
          </div>
        </div>
        <div v-else class="flex items-center space-x-2">
          <div class="flex items-center space-x-2 bg-yellow-100 text-yellow-800 px-3 py-1 rounded-full text-sm font-medium">
            <svg class="h-4 w-4" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
            </svg>
            <span>Training Required</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Training Required Notice -->
    <div v-if="!trainingCompleted" class="bg-yellow-50 border border-yellow-200 rounded-lg p-6 mb-6">
      <div class="flex items-start">
        <svg class="h-6 w-6 text-yellow-400 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
        </svg>
        <div class="ml-3">
          <h3 class="text-sm font-medium text-yellow-800">Training Required</h3>
          <div class="mt-2 text-sm text-yellow-700">
            <p>Before you can analyze documents, you need to complete the training process with sample documents.</p>
            <div class="mt-3">
              <router-link
                to="/training"
                class="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-yellow-800 bg-yellow-100 hover:bg-yellow-200 transition-colors"
              >
                Go to Training
                <svg class="ml-2 h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                </svg>
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Validation Required Notice -->
    <div v-if="trainingCompleted && !validationApproved" class="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-6">
      <div class="flex items-start">
        <svg class="h-6 w-6 text-blue-400 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
        </svg>
        <div class="ml-3">
          <h3 class="text-sm font-medium text-blue-800">Validation Required</h3>
          <div class="mt-2 text-sm text-blue-700">
            <p>Training is complete! Please validate your AI's performance with a test document before proceeding to analysis.</p>
            <div class="mt-3">
              <router-link
                to="/validation"
                class="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-blue-800 bg-blue-100 hover:bg-blue-200 transition-colors"
              >
                Go to Validation
                <svg class="ml-2 h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                </svg>
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Document Upload Section -->
    <div v-if="trainingCompleted && validationApproved" class="space-y-6">
      <!-- Upload Area -->
      <div v-if="!currentDocument && !isAnalyzing" class="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
        <h3 class="text-lg font-medium text-gray-900 mb-4">Upload Document for Analysis</h3>
        
        <DocumentUpload
          v-model="uploadedFile"
          document-type="analysis"
          upload-text="Upload PDF for Analysis"
          subtitle="Select a PDF document to analyze with the trained AI model"
          :progress="uploadProgress"
          :is-uploading="isUploading"
          :show-success="uploadSuccess"
          success-message="Document uploaded! Starting analysis..."
          @file-selected="handleFileSelected"
          @file-removed="handleFileRemoved"
        />
      </div>

      <!-- Analysis Progress -->
      <div v-if="isAnalyzing" class="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-lg font-medium text-gray-900">Analyzing Document</h3>
          <div class="text-sm text-gray-500">
            Session: {{ currentSessionId }}
          </div>
        </div>
        
        <!-- Progress Bar -->
        <div class="mb-4">
          <div class="flex justify-between text-sm text-gray-600 mb-2">
            <span>{{ analysisStatus.message }}</span>
            <span>{{ analysisStatus.progress }}%</span>
          </div>
          <div class="w-full bg-gray-200 rounded-full h-3">
            <div
              class="h-3 bg-blue-500 rounded-full transition-all duration-500"
              :style="{ width: `${analysisStatus.progress}%` }"
            ></div>
          </div>
        </div>
        
        <!-- Current Status -->
        <div class="flex items-center space-x-3 text-sm">
          <LoadingSpinner size="sm" color="blue" />
          <span class="text-gray-700">{{ analysisStatus.message }}</span>
        </div>
        
        <!-- Document Info -->
        <div v-if="currentDocument" class="mt-4 p-3 bg-gray-50 rounded-lg">
          <div class="flex items-center space-x-2 text-sm text-gray-600">
            <svg class="h-4 w-4" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4z" clip-rule="evenodd" />
            </svg>
            <span>{{ currentDocument.filename }}</span>
            <span>•</span>
            <span>{{ formatFileSize(currentDocument.size) }}</span>
          </div>
        </div>
        
        <!-- Cancel Button -->
        <div class="mt-4 flex justify-end">
          <button
            @click="cancelAnalysis"
            class="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors"
          >
            Cancel Analysis
          </button>
        </div>
      </div>

      <!-- Results Section -->
      <div v-if="hasResults && !isAnalyzing">
        <!-- Results Header -->
        <div class="bg-white border border-gray-200 rounded-lg p-6 mb-6 shadow-sm">
          <div class="flex items-center justify-between">
            <div>
              <h3 class="text-lg font-medium text-gray-900">Analysis Complete</h3>
              <p class="text-sm text-gray-600 mt-1">
                Your document has been analyzed successfully
              </p>
            </div>
            
            <div class="flex items-center space-x-3">
              <!-- Export Options -->
              <div class="relative">
                <button
                  @click="showExportMenu = !showExportMenu"
                  class="inline-flex items-center px-3 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors"
                >
                  <svg class="h-4 w-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  Export
                  <svg class="h-4 w-4 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                  </svg>
                </button>
                <!-- Export Dropdown -->
                <div
                  v-if="showExportMenu"
                  class="absolute right-0 mt-2 w-48 bg-white border border-gray-200 rounded-md shadow-lg z-10"
                >
                  <div class="py-1">
                    <button
                      @click="exportResults('json')"
                      class="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                    >
                      Export as JSON
                    </button>
                    <button
                      @click="exportResults('csv')"
                      class="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                    >
                      Export as CSV
                    </button>
                  </div>
                </div>
              </div>
              
              <!-- New Analysis Button -->
              <button
                @click="startNewAnalysis"
                class="inline-flex items-center px-4 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-md hover:bg-blue-700 transition-colors"
              >
                <svg class="h-4 w-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
                </svg>
                New Analysis
              </button>
            </div>
          </div>
        </div>

        <!-- Q&A Results -->
        <QuestionAnswerView
          :questions-answers="questionsAnswers"
          :document-name="currentDocument?.filename || 'Unknown Document'"
          :analysis-timestamp="analysisResults?.analysis_timestamp || ''"
          :processing-time="analysisResults?.processing_time || 0"
          :can-export="true"
          @export="() => showExportMenu = true"
          @save-edit="handleSaveEdit"
          @apply-correction="handleApplyCorrection"
          @regenerate-answer="handleRegenerateAnswer"
        />
      </div>

      <!-- Error State -->
      <div v-if="hasError" :class="[
        'border rounded-lg p-6',
        errorMessage === 'training_required' 
          ? 'bg-amber-50 border-amber-200' 
          : 'bg-red-50 border-red-200'
      ]">
        <!-- Training Required Error -->
        <div v-if="errorMessage === 'training_required'" class="flex items-start">
          <svg class="h-6 w-6 text-amber-400 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
          </svg>
          <div class="ml-3">
            <h3 class="text-sm font-medium text-amber-800">Training Required</h3>
            <div class="mt-2 text-sm text-amber-700">
              <p>The AI model training context is not available. You need to complete the training process before analyzing documents.</p>
              <div class="mt-3 flex space-x-3">
                <router-link
                  to="/training"
                  class="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-amber-800 bg-amber-100 hover:bg-amber-200 transition-colors"
                >
                  <svg class="h-4 w-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                  </svg>
                  Go to Training
                </router-link>
                <button
                  @click="startNewAnalysis"
                  class="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-gray-800 bg-gray-100 hover:bg-gray-200 transition-colors"
                >
                  <svg class="h-4 w-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                  </svg>
                  Reset
                </button>
              </div>
            </div>
          </div>
        </div>
        
        <!-- General Error -->
        <div v-else class="flex items-start">
          <svg class="h-6 w-6 text-red-400 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
          </svg>
          <div class="ml-3">
            <h3 class="text-sm font-medium text-red-800">Analysis Error</h3>
            <div class="mt-2 text-sm text-red-700">
              <p>{{ errorMessage }}</p>
              <div class="mt-3">
                <button
                  @click="retryAnalysis"
                  class="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-red-800 bg-red-100 hover:bg-red-200 transition-colors"
                >
                  Try Again
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useAnalysisStore } from '../stores/analysisStore.js'
import { useDocumentStore } from '../stores/documentStore.js'
import { formatFileSize, exportJSON, exportCSV, formatDateForFilename } from '../utils/fileHelpers.js'
import DocumentUpload from './DocumentUpload.vue'
import QuestionAnswerView from './QuestionAnswerView.vue'
import LoadingSpinner from './LoadingSpinner.vue'
import { validationAPI } from '../services/api.js'

// Stores
const analysisStore = useAnalysisStore()
const documentStore = useDocumentStore()

// Reactive data
const uploadedFile = ref(null)
const uploadProgress = ref(0)
const isUploading = ref(false)
const uploadSuccess = ref(false)
const showExportMenu = ref(false)
const errorMessage = ref('')
const validationApproved = ref(false)

// Computed properties
const trainingCompleted = computed(() => {
  return documentStore.trainingStatus.completed
})

const currentDocument = computed(() => analysisStore.currentDocument)
const currentSessionId = computed(() => analysisStore.currentSession)
const isAnalyzing = computed(() => analysisStore.isAnalyzing)
const analysisStatus = computed(() => analysisStore.analysisStatus)
const analysisResults = computed(() => analysisStore.analysisResults)
const questionsAnswers = computed(() => analysisStore.questionsAnswers)

const hasResults = computed(() => {
  return analysisStore.hasResults && !isAnalyzing.value
})

const hasError = computed(() => {
  return analysisStore.hasErrors || errorMessage.value
})

// Watch for analysis completion
watch(() => analysisStore.analysisStatus.completed, (completed) => {
  if (completed) {
    uploadSuccess.value = true
    setTimeout(() => {
      uploadSuccess.value = false
    }, 3000)
  }
})

// Methods
const handleFileSelected = async (file) => {
  try {
    errorMessage.value = ''
    isUploading.value = true
    uploadProgress.value = 0
    
    // Simulate upload progress
    const progressInterval = setInterval(() => {
      if (uploadProgress.value < 90) {
        uploadProgress.value += 10
      }
    }, 200)
    
    // Upload and analyze document
    await analysisStore.uploadDocumentForAnalysis(file)
    
    clearInterval(progressInterval)
    uploadProgress.value = 100
    isUploading.value = false
    
  } catch (error) {
    isUploading.value = false
    uploadProgress.value = 0
    
    // Check if this is a training context error
    if (error.message && error.message.includes('Training context not available')) {
      errorMessage.value = 'training_required'
      // Refresh training status to sync with backend
      await documentStore.checkTrainingStatus()
    } else {
      errorMessage.value = error.message || 'Failed to upload document'
    }
  }
}

const handleFileRemoved = () => {
  uploadedFile.value = null
  uploadProgress.value = 0
  uploadSuccess.value = false
  errorMessage.value = ''
}

const cancelAnalysis = () => {
  // Reset analysis state
  analysisStore.reset()
  handleFileRemoved()
}

const startNewAnalysis = () => {
  // Reset all states
  analysisStore.reset()
  handleFileRemoved()
  showExportMenu.value = false
}

const retryAnalysis = () => {
  if (uploadedFile.value) {
    errorMessage.value = ''
    handleFileSelected(uploadedFile.value)
  }
}

const exportResults = async (format) => {
  try {
    showExportMenu.value = false
    
    if (format === 'json') {
      const data = await analysisStore.exportResults('json')
      const filename = `analysis_${formatDateForFilename()}.json`
      exportJSON(data.data, filename)
    } else if (format === 'csv') {
      // Convert Q&A to CSV format
      const csvData = questionsAnswers.value.map(qa => ({
        question_number: qa.question_number,
        question: qa.question,
        answer: qa.answer,
        confidence: qa.confidence,
        source_context: qa.source_context
      }))
      const filename = `analysis_${formatDateForFilename()}.csv`
      exportCSV(csvData, filename)
    }
  } catch (error) {
    errorMessage.value = `Export failed: ${error.message}`
  }
}

const handleSaveEdit = async (editData) => {
  try {
    // Update the answer directly in the store
    const qaIndex = questionsAnswers.value.findIndex(qa => qa.question_number === editData.questionNumber)
    if (qaIndex !== -1) {
      questionsAnswers.value[qaIndex].answer = editData.newAnswer
    }
  } catch (error) {
    errorMessage.value = `Failed to save edit: ${error.message}`
  }
}

const handleApplyCorrection = async (correctionData) => {
  try {
    await analysisStore.correctAnswer(
      correctionData.questionNumber,
      correctionData.correctionPrompt,
      correctionData.currentAnswer
    )
  } catch (error) {
    errorMessage.value = `Failed to apply correction: ${error.message}`
  }
}

const handleRegenerateAnswer = async (regenerateData) => {
  try {
    await analysisStore.regenerateAnswer(
      regenerateData.questionNumber,
      regenerateData.additionalContext
    )
  } catch (error) {
    errorMessage.value = `Failed to regenerate answer: ${error.message}`
  }
}

// Close export menu when clicking outside
const handleClickOutside = (event) => {
  if (!event.target.closest('.relative')) {
    showExportMenu.value = false
  }
}

onMounted(async () => {
  document.addEventListener('click', handleClickOutside)
  
  // Check training status on mount
  await documentStore.checkTrainingStatus()
  
  // Check validation status if training is completed
  if (documentStore.trainingStatus.completed) {
    try {
      const validationStatus = await validationAPI.checkValidationReady()
      validationApproved.value = validationStatus.validation_approved
    } catch (error) {
      console.error('Failed to check validation status:', error)
    }
  }
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.document-analyzer {
  @apply w-full max-w-6xl mx-auto;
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
</style> 