<template>
  <div class="answer-editor bg-white border border-gray-200 rounded-lg shadow-sm">
    <!-- Editor Header -->
    <div class="px-4 py-3 border-b border-gray-200 bg-gray-50">
      <div class="flex items-center justify-between">
        <h3 class="text-sm font-medium text-gray-900">
          Edit Answer #{{ questionNumber }}
        </h3>
        <div class="flex items-center space-x-2"> 
          <button
            @click="cancelEdit"
            class="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <svg class="h-5 w-5" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
            </svg>
          </button>
        </div>
      </div>
    </div>

    <!-- Question Display -->
    <div class="px-4 py-3 border-b border-gray-100">
      <div class="text-sm text-gray-600 mb-2">Question:</div>
      <div class="text-gray-900 font-medium">{{ question }}</div>
    </div>

    <!-- Answer Editing Area -->
    <div class="p-4">
      <!-- Tab Navigation -->
      <div class="flex border-b border-gray-200 mb-4">
        <button
          @click="activeTab = 'edit'"
          :class="tabClass('edit')"
          class="px-4 py-2 text-sm font-medium border-b-2 transition-colors"
        >
          Edit Answer
        </button>
        <button
          @click="activeTab = 'prompt'"
          :class="tabClass('prompt')"
          class="px-4 py-2 text-sm font-medium border-b-2 transition-colors"
        >
          Correction Prompt
        </button>
        <button
          @click="activeTab = 'regenerate'"
          :class="tabClass('regenerate')"
          class="px-4 py-2 text-sm font-medium border-b-2 transition-colors"
        >
          Regenerate
        </button>
      </div>

      <!-- Edit Answer Tab -->
      <div v-if="activeTab === 'edit'" class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Original Answer
          </label>
          <div class="p-3 bg-gray-50 border border-gray-200 rounded-md text-sm text-gray-700">
            {{ originalAnswer }}
          </div>
        </div>
        
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Edited Answer
          </label>
          <textarea
            v-model="editedAnswer"
            rows="6"
            class="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm"
            placeholder="Edit the answer here..."
          ></textarea>
        </div>
      </div>

      <!-- Correction Prompt Tab -->
      <div v-if="activeTab === 'prompt'" class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Correction Instructions
          </label>
          <textarea
            v-model="correctionPrompt"
            rows="4"
            class="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm"
            placeholder="Provide specific instructions for how the AI should improve this answer..."
          ></textarea>
          <p class="text-xs text-gray-500 mt-1">
            Be specific about what needs to be changed, added, or improved in the answer.
          </p>
        </div>
        
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Current Answer
          </label>
          <div class="p-3 bg-gray-50 border border-gray-200 rounded-md text-sm text-gray-700 max-h-32 overflow-y-auto">
            {{ currentAnswer }}
          </div>
        </div>
      </div>

      <!-- Regenerate Tab -->
      <div v-if="activeTab === 'regenerate'" class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Additional Context (Optional)
          </label>
          <textarea
            v-model="additionalContext"
            rows="3"
            class="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm"
            placeholder="Provide additional context or information to help generate a better answer..."
          ></textarea>
          <p class="text-xs text-gray-500 mt-1">
            Add any specific requirements, context, or information that should be considered when regenerating the answer.
          </p>
        </div>
        
        <div class="bg-yellow-50 border border-yellow-200 rounded-md p-3">
          <div class="flex">
            <svg class="h-5 w-5 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
            </svg>
            <div class="ml-3">
              <p class="text-sm text-yellow-800">
                Regenerating will create a completely new answer using the AI. The current answer will be replaced.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Action Buttons -->
    <div class="px-4 py-3 border-t border-gray-200 bg-gray-50 flex justify-between">
      <button
        @click="cancelEdit"
        class="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 transition-colors"
      >
        Cancel
      </button>
      
      <div class="flex space-x-3">
        <button
          v-if="activeTab === 'edit'"
          @click="saveDirectEdit"
          :disabled="!canSaveEdit"
          class="px-4 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          <LoadingSpinner v-if="isLoading" size="xs" color="white" inline class="mr-2" />
          Save Changes
        </button>
        
        <button
          v-if="activeTab === 'prompt'"
          @click="applyCorrection"
          :disabled="!canApplyCorrection"
          class="px-4 py-2 text-sm font-medium text-white bg-green-600 border border-transparent rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          <LoadingSpinner v-if="isLoading" size="xs" color="white" inline class="mr-2" />
          Apply Correction
        </button>
        
        <button
          v-if="activeTab === 'regenerate'"
          @click="regenerateAnswer"
          :disabled="isLoading"
          class="px-4 py-2 text-sm font-medium text-white bg-purple-600 border border-transparent rounded-md hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          <LoadingSpinner v-if="isLoading" size="xs" color="white" inline class="mr-2" />
          Regenerate Answer
        </button>
      </div>
    </div>

    <!-- Confidence Indicator -->
    <div v-if="confidence !== null" class="px-4 py-2 border-t border-gray-100 bg-gray-25">
      <div class="flex items-center justify-between text-xs text-gray-500">
        <span>AI Confidence</span>
        <div class="flex items-center space-x-2">
          <div class="w-16 bg-gray-200 rounded-full h-1">
            <div
              class="h-1 rounded-full transition-all duration-300"
              :class="confidenceColor"
              :style="{ width: `${(confidence * 100)}%` }"
            ></div>
          </div>
          <span>{{ Math.round(confidence * 100) }}%</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import LoadingSpinner from './LoadingSpinner.vue'

const props = defineProps({
  questionNumber: {
    type: Number,
    required: true
  },
  question: {
    type: String,
    required: true
  },
  originalAnswer: {
    type: String,
    required: true
  },
  currentAnswer: {
    type: String,
    required: true
  },
  confidence: {
    type: Number,
    default: null
  },
  isLoading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['save-edit', 'apply-correction', 'regenerate', 'cancel'])

// Reactive data
const activeTab = ref('edit')
const editedAnswer = ref(props.currentAnswer)
const correctionPrompt = ref('')
const additionalContext = ref('')

// Computed properties
const canSaveEdit = computed(() => {
  return editedAnswer.value.trim() !== '' && 
         editedAnswer.value !== props.currentAnswer && 
         !props.isLoading
})

const canApplyCorrection = computed(() => {
  return correctionPrompt.value.trim() !== '' && !props.isLoading
})

const confidenceColor = computed(() => {
  if (props.confidence === null) return 'bg-gray-400'
  if (props.confidence >= 0.8) return 'bg-green-500'
  if (props.confidence >= 0.6) return 'bg-yellow-500'
  return 'bg-red-500'
})

const tabClass = (tab) => {
  return activeTab.value === tab
    ? 'text-blue-600 border-blue-600'
    : 'text-gray-500 border-transparent hover:text-gray-700 hover:border-gray-300'
}

// Watch for prop changes
watch(() => props.currentAnswer, (newAnswer) => {
  editedAnswer.value = newAnswer
})

// Methods
const saveDirectEdit = () => {
  if (canSaveEdit.value) {
    emit('save-edit', {
      questionNumber: props.questionNumber,
      newAnswer: editedAnswer.value.trim()
    })
  }
}

const applyCorrection = () => {
  if (canApplyCorrection.value) {
    emit('apply-correction', {
      questionNumber: props.questionNumber,
      correctionPrompt: correctionPrompt.value.trim(),
      currentAnswer: props.currentAnswer
    })
  }
}

const regenerateAnswer = () => {
  emit('regenerate', {
    questionNumber: props.questionNumber,
    additionalContext: additionalContext.value.trim() || null
  })
}

const cancelEdit = () => {
  // Reset form data
  editedAnswer.value = props.currentAnswer
  correctionPrompt.value = ''
  additionalContext.value = ''
  activeTab.value = 'edit'
  
  emit('cancel', props.questionNumber)
}

// Reset form when component is mounted
const resetForm = () => {
  editedAnswer.value = props.currentAnswer
  correctionPrompt.value = ''
  additionalContext.value = ''
  activeTab.value = 'edit'
}

// Expose methods for parent components
defineExpose({
  resetForm,
  cancelEdit
})
</script>

<style scoped>
.answer-editor {
  @apply w-full max-w-4xl;
}

/* Custom scrollbar for text areas */
textarea::-webkit-scrollbar {
  width: 6px;
}

textarea::-webkit-scrollbar-track {
  @apply bg-gray-100 rounded;
}

textarea::-webkit-scrollbar-thumb {
  @apply bg-gray-300 rounded;
}

textarea::-webkit-scrollbar-thumb:hover {
  @apply bg-gray-400;
}
</style> 