<template>
  <div class="question-answer-view">
    <!-- Q&A Header with Stats -->
    <div class="bg-white border border-gray-200 rounded-lg p-6 mb-6 shadow-sm">
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-xl font-semibold text-gray-900">Analysis Results</h2>
        <div class="flex items-center space-x-4">
          <!-- Export Button -->
           <!--
          <button
            @click="$emit('export')"
            :disabled="!canExport"
            class="inline-flex items-center px-3 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            <svg class="h-4 w-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Export
          </button>
          -->
        </div>
      </div>
      
      <!-- Document Info -->
      <div class="flex items-center text-sm text-gray-500 mb-4">
        <svg class="h-4 w-4 mr-2" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4z" clip-rule="evenodd" />
        </svg>
        <span>{{ documentName }}</span>
        <span class="mx-2">•</span>
        <span>{{ formatDate(analysisTimestamp) }}</span>
      </div>
      
      <!-- Stats -->
      <div class="grid grid-cols-1 md:grid-cols-5 gap-4">
        <div class="bg-blue-50 rounded-lg p-4">
          <div class="text-2xl font-bold text-blue-600">{{ totalQuestions }}</div>
          <div class="text-sm text-blue-800">Total Questions</div>
        </div>
        <div class="bg-green-50 rounded-lg p-4">
          <div class="text-2xl font-bold text-green-600">{{ answeredQuestions }}</div>
          <div class="text-sm text-green-800">Answered</div>
        </div>
        <div class="bg-orange-50 rounded-lg p-4">
          <div class="text-2xl font-bold text-orange-600">{{ questionsWithReference }}</div>
          <div class="text-sm text-orange-800">With Reference</div>
        </div>
        <div class="bg-purple-50 rounded-lg p-4">
          <div class="text-2xl font-bold text-purple-600">{{ Math.round(averageConfidence * 100) }}%</div>
          <div class="text-sm text-purple-800">Avg. Confidence</div>
        </div>
        <div class="bg-gray-50 rounded-lg p-4">
          <div class="text-2xl font-bold text-gray-600">{{ processingTime }}s</div>
          <div class="text-sm text-gray-800">Processing Time</div>
        </div>
      </div>
    </div>

    <!-- Questions and Answers -->
    <div class="space-y-6">
      <div
        v-for="qa in questionsAnswers"
        :key="qa.question_number"
        class="bg-white border border-gray-200 rounded-lg shadow-sm overflow-hidden"
      >
        <!-- Question Header -->
        <div class="px-6 py-4 bg-gray-50 border-b border-gray-200">
          <div class="flex items-center justify-between">
            <div class="flex items-center space-x-3">
              <div class="flex-shrink-0">
                <div class="w-8 h-8 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-medium">
                  {{ qa.question_number }}
                </div>
              </div>
              <h3 class="text-lg font-medium text-gray-900">
                Question {{ qa.question_number }}
              </h3>
            </div>
            
            <div class="flex items-center space-x-2">
              <!-- Edit Button -->
              <button
                @click="toggleEdit(qa.question_number)"
                :class="editingQuestions[qa.question_number] ? 'text-red-600 hover:text-red-700' : 'text-gray-400 hover:text-gray-600'"
                class="transition-colors"
              >
                <svg v-if="!editingQuestions[qa.question_number]" class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                </svg>
                <svg v-else class="h-5 w-5" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
                </svg>
              </button>
              
              <!-- Expand/Collapse Button -->
              <button
                @click="toggleExpanded(qa.question_number)"
                class="text-gray-400 hover:text-gray-600 transition-colors"
              >
                <svg
                  :class="{ 'rotate-180': expandedQuestions[qa.question_number] }"
                  class="h-5 w-5 transform transition-transform"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </button>
            </div>
          </div>
        </div>

        <!-- Question Content -->
        <div v-show="expandedQuestions[qa.question_number]" class="px-6 py-4">
          <!-- Question Text -->
          <div class="mb-4">
            <h4 class="text-sm font-medium text-gray-700 mb-2">Question:</h4>
            <p class="text-gray-900">{{ qa.question }}</p>
          </div>

          <!-- Answer Section -->
          <div class="mb-4">
            <!-- Edit Mode -->
            <div v-if="editingQuestions[qa.question_number]" class="mb-4">
              <h4 class="text-sm font-medium text-gray-700 mb-2">Answer:</h4>
              <AnswerEditor
                :question-number="qa.question_number"
                :question="qa.question"
                :original-answer="qa.answer"
                :current-answer="qa.answer"
                :confidence="qa.confidence"
                :is-loading="isEditingAnswer"
                @save-edit="handleSaveEdit"
                @apply-correction="handleApplyCorrection"
                @regenerate="handleRegenerate"
                @cancel="handleCancelEdit"
              />
            </div>
            
            <!-- Display Mode - Side by Side Comparison -->
            <div v-else>
              <!-- Show both answers if reference answer exists -->
              <div v-if="qa.reference_answer" class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <!-- Generated Answer -->
                <div class="space-y-2">
                  <div class="flex items-center space-x-2">
                    <h4 class="text-sm font-medium text-gray-700">Extracted Answer:</h4>
                    <div
                      v-if="qa.confidence !== null"
                      :class="getConfidenceBadgeClass(qa.confidence)"
                      class="px-2 py-1 rounded-full text-xs font-medium"
                    >
                      {{ Math.round(qa.confidence * 100) }}% confidence
                    </div>
                  </div>
                  <div class="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                    <div class="prose prose-sm max-w-none text-gray-900 whitespace-pre-wrap leading-relaxed">
                      {{ qa.answer }}
                    </div>
                  </div>
                </div>
                
                <!-- Reference Answer -->
                <div class="space-y-2">
                  <div class="flex items-center space-x-2">
                    <h4 class="text-sm font-medium text-gray-700">Reference Answer:</h4>
                    <div class="px-2 py-1 bg-green-100 text-green-800 rounded-full text-xs font-medium">
                      From training data
                    </div>
                  </div>
                  <div class="p-4 bg-green-50 border border-green-200 rounded-lg">
                    <div class="prose prose-sm max-w-none text-gray-900 whitespace-pre-wrap leading-relaxed">
                      {{ qa.reference_answer }}
                    </div>
                  </div>
                </div>
              </div>
              
              <!-- Show only generated answer if no reference answer -->
              <div v-else>
                <h4 class="text-sm font-medium text-gray-700 mb-2">Answer:</h4>
                <div class="prose prose-sm max-w-none">
                  <div class="text-gray-900 whitespace-pre-wrap leading-relaxed">
                    {{ qa.answer }}
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Source Context -->
          <div v-if="qa.source_context && !editingQuestions[qa.question_number]" class="border-t border-gray-200 pt-4">
            <details class="group">
              <summary class="flex items-center justify-between cursor-pointer text-sm font-medium text-gray-700 hover:text-gray-900">
                <span>Source Context</span>
                <svg class="h-4 w-4 transform transition-transform group-open:rotate-180" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </summary>
              <div class="mt-2 p-3 bg-gray-50 rounded-md text-sm text-gray-600">
                {{ qa.source_context }}
              </div>
            </details>
          </div>
        </div>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="isLoading" class="flex items-center justify-center py-12">
      <LoadingSpinner text="Loading questions and answers..." size="lg" />
    </div>

    <!-- Empty State -->
    <div v-if="!isLoading && questionsAnswers.length === 0" class="text-center py-12">
      <svg class="h-12 w-12 text-gray-400 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
      </svg>
      <h3 class="text-lg font-medium text-gray-900 mb-2">No Analysis Results</h3>
      <p class="text-gray-500">Upload and analyze a document to see questions and answers here.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { formatDate } from '../utils/fileHelpers.js'
import LoadingSpinner from './LoadingSpinner.vue'
import AnswerEditor from './AnswerEditor.vue'

const props = defineProps({
  questionsAnswers: {
    type: Array,
    default: () => []
  },
  documentName: {
    type: String,
    default: 'Unknown Document'
  },
  analysisTimestamp: {
    type: String,
    default: ''
  },
  processingTime: {
    type: Number,
    default: 0
  },
  isLoading: {
    type: Boolean,
    default: false
  },
  canExport: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits([
  'export',
  'save-edit',
  'apply-correction',
  'regenerate-answer'
])

// Reactive data
const expandedQuestions = ref({})
const editingQuestions = ref({})
const isEditingAnswer = ref(false)

// Computed properties
const totalQuestions = computed(() => props.questionsAnswers.length)

const answeredQuestions = computed(() => {
  return props.questionsAnswers.filter(qa => qa.answer && qa.answer.trim()).length
})

const questionsWithReference = computed(() => {
  return props.questionsAnswers.filter(qa => qa.reference_answer && qa.reference_answer.trim()).length
})

const averageConfidence = computed(() => {
  if (props.questionsAnswers.length === 0) return 0
  
  const confidences = props.questionsAnswers
    .filter(qa => qa.confidence !== null && qa.confidence !== undefined)
    .map(qa => qa.confidence)
  
  if (confidences.length === 0) return 0
  return confidences.reduce((sum, conf) => sum + conf, 0) / confidences.length
})

// Methods
const getConfidenceBadgeClass = (confidence) => {
  if (confidence >= 0.8) {
    return 'bg-green-100 text-green-800'
  } else if (confidence >= 0.6) {
    return 'bg-yellow-100 text-yellow-800'
  } else {
    return 'bg-red-100 text-red-800'
  }
}

const toggleExpanded = (questionNumber) => {
  expandedQuestions.value[questionNumber] = !expandedQuestions.value[questionNumber]
}

const toggleEdit = (questionNumber) => {
  if (editingQuestions.value[questionNumber]) {
    editingQuestions.value[questionNumber] = false
  } else {
    // Close other editing sessions
    editingQuestions.value = {}
    editingQuestions.value[questionNumber] = true
    
    // Ensure the question is expanded
    expandedQuestions.value[questionNumber] = true
  }
}

const handleSaveEdit = async (editData) => {
  try {
    isEditingAnswer.value = true
    await emit('save-edit', editData)
    editingQuestions.value[editData.questionNumber] = false
  } catch (error) {
    console.error('Error saving edit:', error)
  } finally {
    isEditingAnswer.value = false
  }
}

const handleApplyCorrection = async (correctionData) => {
  try {
    isEditingAnswer.value = true
    await emit('apply-correction', correctionData)
    editingQuestions.value[correctionData.questionNumber] = false
  } catch (error) {
    console.error('Error applying correction:', error)
  } finally {
    isEditingAnswer.value = false
  }
}

const handleRegenerate = async (regenerateData) => {
  try {
    isEditingAnswer.value = true
    await emit('regenerate-answer', regenerateData)
    editingQuestions.value[regenerateData.questionNumber] = false
  } catch (error) {
    console.error('Error regenerating answer:', error)
  } finally {
    isEditingAnswer.value = false
  }
}

const handleCancelEdit = (questionNumber) => {
  editingQuestions.value[questionNumber] = false
}

// Initialize expanded state
onMounted(() => {
  // Expand first few questions by default
  props.questionsAnswers.slice(0, 3).forEach(qa => {
    expandedQuestions.value[qa.question_number] = true
  })
})

// Expose methods for parent components
defineExpose({
  expandAll: () => {
    props.questionsAnswers.forEach(qa => {
      expandedQuestions.value[qa.question_number] = true
    })
  },
  collapseAll: () => {
    expandedQuestions.value = {}
  },
  cancelAllEdits: () => {
    editingQuestions.value = {}
  }
})
</script>

<style scoped>
.question-answer-view {
  @apply w-full max-w-6xl mx-auto;
}

/* Smooth transitions for expand/collapse */
.expand-enter-active,
.expand-leave-active {
  transition: all 0.3s ease;
}

.expand-enter-from,
.expand-leave-to {
  opacity: 0;
  max-height: 0;
}

.expand-enter-to,
.expand-leave-from {
  opacity: 1;
  max-height: 1000px;
}

/* Custom prose styles for answers */
.prose {
  @apply text-gray-900;
}

.prose p {
  @apply mb-3 last:mb-0;
}

.prose ul, .prose ol {
  @apply mb-3;
}

.prose li {
  @apply mb-1;
}

/* Enhanced scrollbar for long content */
.overflow-y-auto::-webkit-scrollbar {
  width: 6px;
}

.overflow-y-auto::-webkit-scrollbar-track {
  @apply bg-gray-100 rounded;
}

.overflow-y-auto::-webkit-scrollbar-thumb {
  @apply bg-gray-300 rounded;
}

.overflow-y-auto::-webkit-scrollbar-thumb:hover {
  @apply bg-gray-400;
}
</style> 