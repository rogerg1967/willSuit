<template>
  <div class="validation-view min-h-screen bg-gray-50 py-8">
    <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
      <!-- Header -->
      <div class="text-center mb-8">
        <div class="flex items-center justify-center space-x-4 mb-4">
          <h1 class="text-3xl font-bold text-gray-900">Test Validation</h1>
          <span
            v-if="currentTestNumber > 1 || testHistory.length > 0"
            class="bg-blue-100 text-blue-800 text-sm font-medium px-2.5 py-0.5 rounded"
          >
            Test #{{ currentTestNumber }}
          </span>
        </div>
        <p class="text-lg text-gray-600 max-w-3xl mx-auto">
          Test your AI training by uploading a document and comparing the
          results with expected answers. Provide feedback to improve accuracy
          before proceeding to analysis.
        </p>
      </div>

      <!-- Training Check -->
      <div
        v-if="!trainingCompleted"
        class="bg-yellow-50 border border-yellow-200 rounded-lg p-6 mb-8"
      >
        <div class="flex items-center">
          <svg
            class="h-6 w-6 text-yellow-400"
            fill="currentColor"
            viewBox="0 0 20 20"
          >
            <path
              fill-rule="evenodd"
              d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
              clip-rule="evenodd"
            />
          </svg>
          <div class="ml-3">
            <h3 class="text-sm font-medium text-yellow-800">
              Training Required
            </h3>
            <p class="text-sm text-yellow-700 mt-1">
              You must complete training before proceeding to validation.
            </p>
            <div class="mt-3">
              <router-link
                to="/training"
                class="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-yellow-800 bg-yellow-100 hover:bg-yellow-200 transition-colors"
              >
                Go to Training
                <svg
                  class="ml-2 h-4 w-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M9 5l7 7-7 7"
                  />
                </svg>
              </router-link>
            </div>
          </div>
        </div>
      </div>

      <!-- Tab Navigation -->
      <div v-if="trainingCompleted" class="mb-8">
        <div class="border-b border-gray-200">
          <nav class="-mb-px flex space-x-8">
            <button
              @click="activeTab = 'new-test'"
              :class="[
                activeTab === 'new-test'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300',
                'whitespace-nowrap py-2 px-1 border-b-2 font-medium text-sm',
              ]"
            >
              New Test
            </button>
            <button
              @click="activeTab = 'session-management'"
              :class="[
                activeTab === 'session-management'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300',
                'whitespace-nowrap py-2 px-1 border-b-2 font-medium text-sm',
              ]"
            >
              Session Management
            </button>
            <button
              v-if="currentSessionId"
              @click="activeTab = 'current-test'"
              :class="[
                activeTab === 'current-test'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300',
                'whitespace-nowrap py-2 px-1 border-b-2 font-medium text-sm',
              ]"
            >
              Current Test Results
            </button>
          </nav>
        </div>
      </div>

      <!-- Session Management Tab -->
      <div v-if="trainingCompleted && activeTab === 'session-management'">
        <TestSessionManager @view-session="viewSessionDetails" />
      </div>

      <!-- New Test Tab -->
      <div v-if="trainingCompleted && activeTab === 'new-test'">
        <!-- Validation Steps -->
        <div
          class="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-8"
        >
          <h2 class="text-xl font-semibold text-gray-900 mb-4">
            Validation Process
          </h2>
          <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div class="flex items-start space-x-3">
              <div class="flex-shrink-0">
                <div
                  :class="getStepClass(1)"
                  class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium"
                >
                  1
                </div>
              </div>
              <div>
                <h3 class="font-medium text-gray-900">Upload Test Document</h3>
                <p class="text-sm text-gray-600">
                  Upload a document to test AI analysis
                </p>
              </div>
            </div>

            <div class="flex items-start space-x-3">
              <div class="flex-shrink-0">
                <div
                  :class="getStepClass(2)"
                  class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium"
                >
                  2
                </div>
              </div>
              <div>
                <h3 class="font-medium text-gray-900">Review Results</h3>
                <p class="text-sm text-gray-600">
                  Compare AI answers with expected results
                </p>
              </div>
            </div>

            <div class="flex items-start space-x-3">
              <div class="flex-shrink-0">
                <div
                  :class="getStepClass(3)"
                  class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium"
                >
                  3
                </div>
              </div>
              <div>
                <h3 class="font-medium text-gray-900">Provide Feedback</h3>
                <p class="text-sm text-gray-600">
                  Give feedback to improve AI responses
                </p>
              </div>
            </div>

            <div class="flex items-start space-x-3">
              <div class="flex-shrink-0">
                <div
                  :class="getStepClass(4)"
                  class="w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium"
                >
                  4
                </div>
              </div>
              <div>
                <h3 class="font-medium text-gray-900">Approve & Proceed</h3>
                <p class="text-sm text-gray-600">
                  Approve validation and start analysis
                </p>
              </div>
            </div>
          </div>
        </div>

        <!-- Test Document Upload -->
        <div
          v-if="!testResults"
          class="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-8"
        >
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-medium text-gray-900">
              Upload Test Document
            </h3>
            <span
              v-if="currentTestNumber > 1 || testHistory.length > 0"
              class="bg-blue-100 text-blue-800 text-xs font-medium px-2 py-1 rounded"
            >
              Test #{{ currentTestNumber }}
            </span>
          </div>
          <div
            v-if="testHistory.length > 0"
            class="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-md"
          >
            <div class="flex items-center">
              <svg
                class="h-5 w-5 text-blue-400"
                fill="currentColor"
                viewBox="0 0 20 20"
              >
                <path
                  fill-rule="evenodd"
                  d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
                  clip-rule="evenodd"
                />
              </svg>
              <p class="ml-3 text-sm text-blue-700">
                Starting a new test session. Previous test results are saved in
                the history below.
              </p>
            </div>
          </div>

          <div class="mb-4">
            <label class="block text-sm font-medium text-gray-700 mb-2">
              Test Document (PDF)
            </label>
            <input
              ref="fileInput"
              type="file"
              accept=".pdf"
              @change="handleFileSelect"
              class="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
            />
          </div>

          <div class="mb-4">
            <label class="block text-sm font-medium text-gray-700 mb-2">
              Expected Answers (Optional JSON)
            </label>
            <textarea
              v-model="expectedAnswers"
              rows="4"
              class="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm"
              placeholder='[{"question_number": 1, "answer": "Expected answer 1"}, {"question_number": 2, "answer": "Expected answer 2"}]'
            ></textarea>
            <p class="text-xs text-gray-500 mt-1">
              Provide expected answers in JSON format for comparison (optional)
            </p>
          </div>

          <button
            @click="uploadTestDocument"
            :disabled="!selectedFile || isAnalyzing"
            class="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <svg
              v-if="isAnalyzing"
              class="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
            >
              <circle
                class="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                stroke-width="4"
              ></circle>
              <path
                class="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
              ></path>
            </svg>
            {{ isAnalyzing ? "Analyzing..." : "Upload & Analyze" }}
          </button>
        </div>
      </div>

      <!-- Current Test Results Tab -->
      <div
        v-if="trainingCompleted && activeTab === 'current-test' && testResults"
      >
        <!-- Test Results -->
        <div class="space-y-6">
          <!-- Results Summary -->
          <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div class="flex items-center justify-between mb-4">
              <div class="flex items-center space-x-3">
                <h3 class="text-lg font-medium text-gray-900">Test Results</h3>
                <span
                  class="bg-blue-100 text-blue-800 text-xs font-medium px-2 py-1 rounded"
                >
                  Test #{{ currentTestNumber }}
                </span>
                <span
                  v-if="currentSessionId"
                  class="bg-gray-100 text-gray-800 text-xs font-medium px-2 py-1 rounded font-mono"
                >
                  {{ currentSessionId.substring(0, 8) }}...
                </span>
              </div>
              <div class="flex items-center space-x-4">
                <div
                  v-if="testResults.overall_accuracy !== null"
                  class="text-sm"
                >
                  <span class="text-gray-600">Overall Accuracy:</span>
                  <span
                    :class="getAccuracyClass(testResults.overall_accuracy)"
                    class="font-medium ml-1"
                  >
                    {{ Math.round(testResults.overall_accuracy * 100) }}%
                  </span>
                </div>
                <div class="text-sm text-gray-600">
                  {{ testResults.total_questions }} Questions
                </div>
                <button
                  @click="showPrompt"
                  class="inline-flex items-center px-3 py-2 border border-gray-300 text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                >
                  <svg
                    class="h-4 w-4 mr-1"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                    />
                  </svg>
                  Show Prompt
                </button>
                <button
                  @click="startNewTest"
                  class="inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md text-blue-700 bg-blue-100 hover:bg-blue-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                >
                  <svg
                    class="h-4 w-4 mr-1"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M12 6v6m0 0v6m0-6h6m-6 0H6"
                    />
                  </svg>
                  New Test
                </button>
              </div>
            </div>

            <div class="text-sm text-gray-600 mb-4">
              Document: {{ testResults.test_document_filename }}
            </div>
          </div>

          <!-- Test Results Content (rest of the existing template) -->
          <!-- Questions and Answers -->
          <div class="space-y-4">
            <div
              v-for="qa in sortedQuestions"
              :key="qa.question_number"
              class="bg-white rounded-lg shadow-sm border border-gray-200 p-6"
            >
              <div class="flex items-start justify-between mb-4">
                <h4 class="text-lg font-medium text-gray-900">
                  Question {{ qa.question_number }}
                </h4>
                <div class="flex items-center space-x-2">
                  <div v-if="qa.accuracy_score !== null" class="text-sm">
                    <span
                      :class="getAccuracyClass(qa.accuracy_score)"
                      class="font-medium"
                    >
                      {{ Math.round(qa.accuracy_score * 100) }}%
                    </span>
                  </div>
                  <div
                    v-if="qa.confidence !== null"
                    class="text-xs text-gray-500"
                  >
                    Confidence: {{ Math.round(qa.confidence * 100) }}%
                  </div>
                </div>
              </div>

              <div class="mb-4">
                <p class="text-gray-900 font-medium mb-2">{{ qa.question }}</p>
              </div>

              <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                <div>
                  <h5 class="text-sm font-medium text-gray-700 mb-2">
                    AI Answer
                  </h5>
                  <div class="bg-gray-50 rounded-md p-3 text-sm">
                    {{ qa.ai_answer }}
                  </div>
                </div>
                <div v-if="qa.expected_answer">
                  <h5 class="text-sm font-medium text-gray-700 mb-2">
                    Expected Answer
                  </h5>
                  <div class="bg-blue-50 rounded-md p-3 text-sm">
                    {{ qa.expected_answer }}
                  </div>
                </div>
              </div>

              <!-- Feedback Section -->
              <!-- v-if="(qa.feedback_history && qa.feedback_history.length > 0) || getFeedbackToDisplay(qa).length > 0" -->
              <div class="mb-4">
                <div class="flex items-center justify-between mb-2">
                  <h5 class="text-sm font-medium text-gray-700">
                    Feedback History
                  </h5>
                  <div class="flex items-center space-x-2">
                    <!-- Button to show all feedbacks for that question prompt -->
                    <button
                      @click="showFeedbackModal(qa)"
                      class="inline-flex items-center px-2 py-1 border border-blue-300 text-xs font-medium rounded text-blue-700 bg-blue-50 hover:bg-blue-100 focus:outline-none focus:ring-1 focus:ring-offset-1 focus:ring-blue-500"
                      :title="'View all feedbacks for this question that will be sent to LLM'"
                    >
                      <svg
                        class="h-3 w-3 mr-1"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          stroke-width="2"
                          d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
                        />
                        <path
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          stroke-width="2"
                          d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"
                        />
                      </svg>
                      Prompt
                    </button>

                    <!-- Loading indicator for all sessions feedback -->
                    <div
                      v-if="isLoadingAllSessionsFeedback(qa)"
                      class="flex items-center space-x-1"
                    >
                      <div
                        class="w-3 h-3 border-2 border-blue-600 border-t-transparent rounded-full animate-spin"
                      ></div>
                      <span class="text-xs text-blue-600">Loading...</span>
                    </div>
                  </div>
                </div>
                <div class="space-y-2">
                  <div
                    v-for="(feedback, index) in getAllFeedbackToDisplay(qa)"
                    :key="feedback.feedback_uuid || index"
                    class="border rounded-md p-3"
                    :class="
                      feedback.isFromOtherSession
                        ? 'bg-blue-50 border-blue-200'
                        : 'bg-yellow-50 border-yellow-200'
                    "
                  >
                    <!-- Feedback display mode -->
                    <div v-if="!feedback.isEditing">
                      <!-- Session info display -->
                      <div
                        v-if="feedback.isFromOtherSession"
                        class="mb-2 pb-2 border-b border-blue-300"
                      >
                        <div class="flex items-center space-x-2 text-xs">
                          <span class="font-medium text-blue-800"
                            >Session:</span
                          >
                          <span class="text-blue-700">{{
                            feedback.session_info.session_name ||
                            feedback.session_info.session_uuid
                          }}</span>
                          <span class="text-blue-600">•</span>
                          <span class="text-blue-600">{{
                            feedback.session_info.test_document_filename
                          }}</span>
                          <span class="text-blue-600">•</span>
                          <span class="text-blue-600">{{
                            formatDate(feedback.session_info.created_at)
                          }}</span>
                          <span
                            v-if="feedback.session_info.validation_status"
                            class="px-1.5 py-0.5 rounded text-xs"
                            :class="
                              feedback.session_info.validation_status ===
                              'approved'
                                ? 'bg-green-100 text-green-700'
                                : 'bg-orange-100 text-orange-700'
                            "
                          >
                            {{ feedback.session_info.validation_status }}
                          </span>
                        </div>
                      </div>

                      <div class="flex items-start justify-between mb-2">
                        <div class="flex items-center space-x-2">
                          <span
                            class="text-xs font-medium"
                            :class="
                              feedback.isFromOtherSession
                                ? 'text-blue-800'
                                : 'text-yellow-800'
                            "
                          >
                            Round {{ feedback.feedback_round }}
                          </span>
                          <span
                            class="text-xs px-1.5 py-0.5 rounded"
                            :class="
                              feedback.isFromOtherSession
                                ? 'bg-blue-200 text-blue-700'
                                : 'bg-yellow-200 text-yellow-700'
                            "
                          >
                            {{ feedback.improvement_priority }}
                          </span>
                          <!-- Session type label -->
                          <span
                            class="text-xs px-1.5 py-0.5 rounded font-medium"
                            :class="
                              feedback.isFromOtherSession
                                ? 'bg-blue-100 text-blue-800 border border-blue-300'
                                : 'bg-green-100 text-green-800 border border-green-300'
                            "
                          >
                            {{
                              feedback.isFromOtherSession
                                ? "Other Session"
                                : "Current"
                            }}
                          </span>
                        </div>
                        <div class="flex items-center space-x-2">
                          <span
                            class="text-xs"
                            :class="
                              feedback.isFromOtherSession
                                ? 'text-blue-600'
                                : 'text-yellow-600'
                            "
                            >{{ formatDate(feedback.created_at) }}</span
                          >
                          <!-- Edit and Delete buttons (available for all feedback entries) -->
                          <div class="flex items-center space-x-1 ml-2">
                            <button
                              @click="startEditFeedback(feedback)"
                              class="text-blue-600 hover:text-blue-800 hover:bg-blue-100 text-xs p-1 rounded"
                              :title="
                                feedback.isFromOtherSession
                                  ? 'Edit feedback from another session'
                                  : 'Edit feedback'
                              "
                            >
                              <svg
                                class="w-3 h-3"
                                fill="none"
                                stroke="currentColor"
                                viewBox="0 0 24 24"
                              >
                                <path
                                  stroke-linecap="round"
                                  stroke-linejoin="round"
                                  stroke-width="2"
                                  d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
                                ></path>
                              </svg>
                            </button>
                            <button
                              @click="deleteFeedback(feedback, qa)"
                              class="text-red-600 hover:text-red-800 text-xs p-1 rounded hover:bg-red-100"
                              :title="
                                feedback.isFromOtherSession
                                  ? 'Delete feedback from another session'
                                  : 'Delete feedback'
                              "
                            >
                              <svg
                                class="w-3 h-3"
                                fill="none"
                                stroke="currentColor"
                                viewBox="0 0 24 24"
                              >
                                <path
                                  stroke-linecap="round"
                                  stroke-linejoin="round"
                                  stroke-width="2"
                                  d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                                ></path>
                              </svg>
                            </button>
                          </div>
                        </div>
                      </div>
                      <p
                        class="text-sm mb-1"
                        :class="
                          feedback.isFromOtherSession
                            ? 'text-blue-800'
                            : 'text-yellow-800'
                        "
                      >
                        {{ feedback.feedback_text }}
                      </p>
                      <div
                        v-if="feedback.suggested_answer"
                        class="text-xs"
                        :class="
                          feedback.isFromOtherSession
                            ? 'text-blue-700'
                            : 'text-yellow-700'
                        "
                      >
                        <strong>Suggested:</strong>
                        {{ feedback.suggested_answer }}
                      </div>
                    </div>

                    <!-- Feedback edit mode -->
                    <div v-else class="space-y-3">
                      <div class="flex items-start justify-between mb-2">
                        <span class="text-xs font-medium text-yellow-800">
                          Editing Round {{ feedback.feedback_round }}
                        </span>
                        <span class="text-xs text-yellow-600">{{
                          formatDate(feedback.created_at)
                        }}</span>
                      </div>

                      <div>
                        <label
                          class="block text-xs font-medium text-gray-700 mb-1"
                        >
                          Feedback
                        </label>
                        <textarea
                          v-model="feedback.editFeedbackText"
                          rows="2"
                          class="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-xs"
                        ></textarea>
                      </div>

                      <div>
                        <label
                          class="block text-xs font-medium text-gray-700 mb-1"
                        >
                          Suggested Answer (Optional)
                        </label>
                        <textarea
                          v-model="feedback.editSuggestedAnswer"
                          rows="2"
                          class="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-xs"
                        ></textarea>
                      </div>

                      <div>
                        <label
                          class="block text-xs font-medium text-gray-700 mb-1"
                        >
                          Priority
                        </label>
                        <select
                          v-model="feedback.editPriority"
                          class="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 text-xs"
                        >
                          <option value="low">Low</option>
                          <option value="medium">Medium</option>
                          <option value="high">High</option>
                          <option value="critical">Critical</option>
                        </select>
                      </div>

                      <div class="flex items-center space-x-2">
                        <button
                          @click="saveFeedbackEdit(feedback, qa)"
                          :disabled="
                            !feedback.editFeedbackText || savingFeedbackEdit
                          "
                          class="inline-flex items-center px-2 py-1 border border-transparent text-xs font-medium rounded text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-1 focus:ring-offset-1 focus:ring-green-500 disabled:opacity-50"
                        >
                          <svg
                            v-if="savingFeedbackEdit"
                            class="animate-spin -ml-1 mr-1 h-3 w-3 text-white"
                            xmlns="http://www.w3.org/2000/svg"
                            fill="none"
                            viewBox="0 0 24 24"
                          >
                            <circle
                              class="opacity-25"
                              cx="12"
                              cy="12"
                              r="10"
                              stroke="currentColor"
                              stroke-width="4"
                            ></circle>
                            <path
                              class="opacity-75"
                              fill="currentColor"
                              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                            ></path>
                          </svg>
                          Save
                        </button>
                        <button
                          @click="cancelFeedbackEdit(feedback)"
                          class="inline-flex items-center px-2 py-1 border border-gray-300 text-xs font-medium rounded text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-1 focus:ring-offset-1 focus:ring-blue-500"
                        >
                          Cancel
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Feedback Form -->
              <div class="border-t border-gray-200 pt-4">
                <div
                  v-if="!qa.showFeedbackForm"
                  class="flex items-center justify-between"
                >
                  <span class="text-sm text-gray-600">
                    {{
                      qa.feedback_provided
                        ? "Feedback provided"
                        : "No feedback yet"
                    }}
                  </span>
                  <button
                    @click="qa.showFeedbackForm = true"
                    class="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                  >
                    <svg
                      class="h-4 w-4 mr-1"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        stroke-width="2"
                        d="M7 8h10m0 0V6a2 2 0 00-2-2H9a2 2 0 00-2 2v2m0 0v10a2 2 0 002 2h6a2 2 0 002-2V8M9 12h6"
                      />
                    </svg>
                    {{
                      qa.feedback_provided
                        ? "Add More Feedback"
                        : "Provide Feedback"
                    }}
                  </button>
                </div>

                <div v-else class="space-y-4">
                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Feedback</label
                    >
                    <textarea
                      v-model="qa.feedbackText"
                      rows="3"
                      class="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm"
                      placeholder="Describe what's wrong with this answer or how it could be improved..."
                    ></textarea>
                  </div>

                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Suggested Answer (Optional)</label
                    >
                    <textarea
                      v-model="qa.suggestedAnswer"
                      rows="2"
                      class="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm"
                      placeholder="Provide a better answer..."
                    ></textarea>
                  </div>

                  <div>
                    <label class="block text-sm font-medium text-gray-700 mb-1"
                      >Priority</label
                    >
                    <select
                      v-model="qa.priority"
                      class="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm"
                    >
                      <option value="low">Low</option>
                      <option value="medium">Medium</option>
                      <option value="high">High</option>
                      <option value="critical">Critical</option>
                    </select>
                  </div>

                  <div class="flex items-center space-x-3">
                    <button
                      @click="submitFeedback(qa)"
                      :disabled="!qa.feedbackText || submittingFeedback"
                      class="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      <svg
                        v-if="submittingFeedback"
                        class="animate-spin -ml-1 mr-2 h-4 w-4 text-white"
                        xmlns="http://www.w3.org/2000/svg"
                        fill="none"
                        viewBox="0 0 24 24"
                      >
                        <circle
                          class="opacity-25"
                          cx="12"
                          cy="12"
                          r="10"
                          stroke="currentColor"
                          stroke-width="4"
                        ></circle>
                        <path
                          class="opacity-75"
                          fill="currentColor"
                          d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                        ></path>
                      </svg>
                      Submit Feedback
                    </button>
                    <button
                      @click="qa.showFeedbackForm = false"
                      class="inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Validation Actions -->
          <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 class="text-lg font-medium text-gray-900 mb-4">
              Validation Review
            </h3>

            <div class="space-y-4">
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">
                  Additional Notes (Optional)
                </label>
                <textarea
                  v-model="validationNotes"
                  rows="3"
                  class="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 sm:text-sm"
                  placeholder="Any additional notes about this validation session..."
                ></textarea>
              </div>

              <div class="flex items-center justify-between">
                <div class="text-sm text-gray-600">
                  Ready to approve this validation and proceed to document
                  analysis?
                </div>
                <div class="flex items-center space-x-3">
                  <button
                    @click="approveValidation(false)"
                    :disabled="submittingApproval"
                    class="inline-flex items-center px-4 py-2 border border-orange-300 text-sm font-medium rounded-md text-orange-700 bg-white hover:bg-orange-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-orange-500 disabled:opacity-50"
                  >
                    Needs Improvement
                  </button>
                  <button
                    @click="approveValidation(true)"
                    :disabled="submittingApproval"
                    class="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500 disabled:opacity-50"
                  >
                    <svg
                      v-if="submittingApproval"
                      class="animate-spin -ml-1 mr-2 h-4 w-4 text-white"
                      xmlns="http://www.w3.org/2000/svg"
                      fill="none"
                      viewBox="0 0 24 24"
                    >
                      <circle
                        class="opacity-25"
                        cx="12"
                        cy="12"
                        r="10"
                        stroke="currentColor"
                        stroke-width="4"
                      ></circle>
                      <path
                        class="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                      ></path>
                    </svg>
                    Approve & Proceed
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Test History (keeping existing functionality) -->
      <div
        v-if="testHistory.length > 0 && activeTab !== 'session-management'"
        class="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mt-6"
      >
        <h3 class="text-lg font-medium text-gray-900 mb-4">
          Previous Test Sessions
        </h3>
        <div class="space-y-3">
          <div
            v-for="(historyItem, index) in testHistory"
            :key="index"
            class="flex items-center justify-between p-3 bg-gray-50 rounded-md"
          >
            <div>
              <div class="text-sm font-medium text-gray-900">
                Test #{{ historyItem.testNumber }} -
                {{ historyItem.document_filename }}
              </div>
              <div class="text-xs text-gray-500">
                {{ formatDate(historyItem.timestamp) }}
                • {{ historyItem.total_questions }} questions •
                {{ historyItem.validation_status || "Unknown Status" }}
              </div>
            </div>
            <div class="flex items-center space-x-2">
              <span
                v-if="historyItem.overall_accuracy"
                :class="getAccuracyClass(historyItem.overall_accuracy)"
                class="text-sm font-medium"
              >
                {{ Math.round(historyItem.overall_accuracy * 100) }}%
              </span>
              <button
                @click="loadTestFromHistory(historyItem)"
                class="text-blue-600 hover:text-blue-800 text-sm font-medium"
              >
                View
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Prompt Display Modal -->
    <div
      v-if="showPromptModal"
      class="fixed inset-0 z-50 overflow-y-auto"
      @click.self="closePromptModal"
    >
      <div
        class="flex items-center justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0"
      >
        <div
          class="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity"
          @click="closePromptModal"
        ></div>

        <span class="hidden sm:inline-block sm:align-middle sm:h-screen"
          >&#8203;</span
        >

        <div
          class="inline-block align-bottom bg-white rounded-lg px-4 pt-5 pb-4 text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-6xl sm:w-full sm:p-6"
        >
          <div class="sm:flex sm:items-start">
            <div class="w-full">
              <div class="flex items-center justify-between mb-4">
                <div class="flex items-center space-x-3">
                  <div class="flex-shrink-0">
                    <svg
                      class="h-8 w-8 text-blue-600"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        stroke-width="2"
                        d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                      />
                    </svg>
                  </div>
                  <div>
                    <h3 class="text-lg font-medium text-gray-900">
                      Test Prompt Preview
                    </h3>
                    <p class="text-sm text-gray-500">
                      Complete prompt that would be sent to the LLM
                    </p>
                  </div>
                </div>
                <button
                  @click="closePromptModal"
                  class="rounded-md bg-white text-gray-400 hover:text-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
                >
                  <span class="sr-only">Close</span>
                  <svg
                    class="h-6 w-6"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M6 18L18 6M6 6l12 12"
                    />
                  </svg>
                </button>
              </div>

              <!-- Loading State -->
              <div
                v-if="loadingPrompt"
                class="flex items-center justify-center py-8"
              >
                <div class="flex items-center space-x-3">
                  <div
                    class="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"
                  ></div>
                  <span class="text-gray-600">Loading prompt...</span>
                </div>
              </div>

              <!-- Error State -->
              <div
                v-if="promptError"
                class="bg-red-50 border border-red-200 rounded-lg p-4 mb-4"
              >
                <div class="flex">
                  <svg
                    class="h-5 w-5 text-red-400"
                    fill="currentColor"
                    viewBox="0 0 20 20"
                  >
                    <path
                      fill-rule="evenodd"
                      d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                      clip-rule="evenodd"
                    />
                  </svg>
                  <div class="ml-3">
                    <h3 class="text-sm font-medium text-red-800">
                      Error Loading Prompt
                    </h3>
                    <p class="mt-1 text-sm text-red-700">{{ promptError }}</p>
                  </div>
                </div>
              </div>

              <!-- Prompt Content -->
              <div
                v-if="promptData && !loadingPrompt && !promptError"
                class="space-y-6"
              >
                <!-- Prompt Stats -->
                <div class="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h4 class="text-sm font-medium text-blue-900 mb-2">
                    Prompt Statistics
                  </h4>
                  <div class="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                      <span class="text-blue-600">Total Length:</span>
                      <span class="ml-1 font-medium"
                        >{{
                          promptData.prompt_components?.total_prompt_length?.toLocaleString() ||
                          0
                        }}
                        chars</span
                      >
                    </div>
                    <div>
                      <span class="text-blue-600">Messages:</span>
                      <span class="ml-1 font-medium">{{
                        promptData.total_messages || 0
                      }}</span>
                    </div>
                    <div>
                      <span class="text-blue-600">Has Feedback:</span>
                      <span class="ml-1 font-medium">{{
                        promptData.has_feedback_context ? "Yes" : "No"
                      }}</span>
                    </div>
                    <div>
                      <span class="text-blue-600">Test File:</span>
                      <span class="ml-1 font-medium">{{
                        promptData.test_filename || "N/A"
                      }}</span>
                    </div>
                  </div>
                </div>

                <!-- Prompt Sections -->
                <div class="space-y-4">
                  <!-- Training Context -->
                  <div
                    v-if="promptData.training_context"
                    class="border border-gray-200 rounded-lg"
                  >
                    <div class="bg-gray-50 px-4 py-3 border-b border-gray-200">
                      <h4 class="text-sm font-medium text-gray-900">
                        Training Context
                      </h4>
                      <p class="text-xs text-gray-500 mt-1">
                        {{
                          promptData.prompt_components?.training_context_length?.toLocaleString() ||
                          0
                        }}
                        characters
                      </p>
                    </div>
                    <div class="p-4">
                      <pre
                        class="text-xs text-gray-700 whitespace-pre-wrap font-mono bg-gray-50 p-3 rounded border overflow-auto max-h-40"
                        >{{ promptData.training_context }}</pre
                      >
                    </div>
                  </div>

                  <!-- Feedback Context -->
                  <div
                    v-if="promptData.feedback_context"
                    class="border border-gray-200 rounded-lg"
                  >
                    <div
                      class="bg-yellow-50 px-4 py-3 border-b border-yellow-200"
                    >
                      <h4 class="text-sm font-medium text-gray-900">
                        Feedback Context
                      </h4>
                      <p class="text-xs text-gray-500 mt-1">
                        {{
                          promptData.prompt_components?.feedback_context_length?.toLocaleString() ||
                          0
                        }}
                        characters
                      </p>
                    </div>
                    <div class="p-4">
                      <pre
                        class="text-xs text-gray-700 whitespace-pre-wrap font-mono bg-yellow-50 p-3 rounded border overflow-auto max-h-40"
                        >{{ promptData.feedback_context }}</pre
                      >
                    </div>
                  </div>

                  <!-- Analysis Prompt -->
                  <div
                    v-if="promptData.analysis_prompt"
                    class="border border-gray-200 rounded-lg"
                  >
                    <div
                      class="bg-green-50 px-4 py-3 border-b border-green-200"
                    >
                      <h4 class="text-sm font-medium text-gray-900">
                        Analysis Instructions
                      </h4>
                      <p class="text-xs text-gray-500 mt-1">
                        {{
                          promptData.prompt_components?.analysis_prompt_length?.toLocaleString() ||
                          0
                        }}
                        characters
                      </p>
                    </div>
                    <div class="p-4">
                      <pre
                        class="text-xs text-gray-700 whitespace-pre-wrap font-mono bg-green-50 p-3 rounded border overflow-auto max-h-40"
                        >{{ promptData.analysis_prompt }}</pre
                      >
                    </div>
                  </div>

                  <!-- Training Messages Info -->
                  <div
                    v-if="
                      promptData.training_messages_info &&
                      promptData.training_messages_info.length > 0
                    "
                    class="border border-gray-200 rounded-lg"
                  >
                    <div
                      class="bg-purple-50 px-4 py-3 border-b border-purple-200"
                    >
                      <h4 class="text-sm font-medium text-gray-900">
                        Training Documents
                      </h4>
                      <p class="text-xs text-gray-500 mt-1">
                        {{ promptData.training_messages_info.length }} training
                        documents attached
                      </p>
                    </div>
                    <div class="p-4">
                      <div class="space-y-2">
                        <div
                          v-for="msg in promptData.training_messages_info"
                          :key="msg.message_index"
                          class="flex items-center justify-between p-2 bg-purple-50 rounded border text-xs"
                        >
                          <div class="flex items-center space-x-2">
                            <span
                              class="bg-purple-200 text-purple-800 px-2 py-1 rounded font-medium"
                              >#{{ msg.message_index }}</span
                            >
                            <span class="text-gray-700">{{
                              msg.message_type
                            }}</span>
                            <span class="text-gray-500"
                              >({{ msg.content_blocks }} content blocks)</span
                            >
                          </div>
                          <span class="text-purple-600 font-medium">{{
                            msg.role
                          }}</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Modal Actions -->
              <div class="mt-6 flex justify-end space-x-3">
                <button
                  @click="copyPromptToClipboard"
                  :disabled="!promptData || loadingPrompt"
                  class="inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <svg
                    class="h-4 w-4 mr-2"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"
                    />
                  </svg>
                  Copy to Clipboard
                </button>
                <button
                  @click="closePromptModal"
                  class="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Feedback Modal -->
    <div
      v-if="showFeedbackModalState"
      class="fixed inset-0 z-50 overflow-y-auto"
      @click.self="closeFeedbackModal"
    >
      <div
        class="flex items-center justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0"
      >
        <div
          class="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity"
          @click="closeFeedbackModal"
        ></div>

        <span class="hidden sm:inline-block sm:align-middle sm:h-screen"
          >&#8203;</span
        >

        <div
          class="inline-block align-bottom bg-white rounded-lg px-4 pt-5 pb-4 text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-6xl sm:w-full sm:p-6"
        >
          <div class="sm:flex sm:items-start">
            <div class="w-full">
              <div class="flex items-center justify-between mb-4">
                <div class="flex items-center space-x-3">
                  <div class="flex-shrink-0">
                    <svg
                      class="h-8 w-8 text-yellow-600"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        stroke-width="2"
                        d="M7 8h10m0 0V6a2 2 0 00-2-2H9a2 2 0 00-2 2v2m0 0v10a2 2 0 002 2h6a2 2 0 002-2V8M9 12h6"
                      />
                    </svg>
                  </div>
                  <div>
                    <h3 class="text-lg font-medium text-gray-900">
                      All Feedbacks for Question {{ modalFeedbackData?.question_number }}
                    </h3>
                    <p class="text-sm text-gray-500">
                      Complete feedback history that will be attached to LLM when doing analysis
                    </p>
                  </div>
                </div>
                <button
                  @click="closeFeedbackModal"
                  class="rounded-md bg-white text-gray-400 hover:text-gray-500 focus:outline-none focus:ring-2 focus:ring-yellow-500 focus:ring-offset-2"
                >
                  <span class="sr-only">Close</span>
                  <svg
                    class="h-6 w-6"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M6 18L18 6M6 6l12 12"
                    />
                  </svg>
                </button>
              </div>

              <!-- Loading State -->
              <div
                v-if="loadingModalFeedback"
                class="flex items-center justify-center py-8"
              >
                <div class="flex items-center space-x-3">
                  <div
                    class="animate-spin rounded-full h-6 w-6 border-b-2 border-yellow-600"
                  ></div>
                  <span class="text-gray-600">Loading feedback history...</span>
                </div>
              </div>

              <!-- Error State -->
              <div
                v-if="modalFeedbackError"
                class="bg-red-50 border border-red-200 rounded-lg p-4 mb-4"
              >
                <div class="flex">
                  <svg
                    class="h-5 w-5 text-red-400"
                    fill="currentColor"
                    viewBox="0 0 20 20"
                  >
                    <path
                      fill-rule="evenodd"
                      d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                      clip-rule="evenodd"
                    />
                  </svg>
                  <div class="ml-3">
                    <h3 class="text-sm font-medium text-red-800">
                      Error Loading Feedback
                    </h3>
                    <p class="mt-1 text-sm text-red-700">{{ modalFeedbackError }}</p>
                  </div>
                </div>
              </div>

              <!-- Question Info -->
              <div
                v-if="modalFeedbackData && !loadingModalFeedback && !modalFeedbackError"
                class="mb-6"
              >
                <div class="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h4 class="text-sm font-medium text-blue-900 mb-2">
                    Question Details
                  </h4>
                  <div class="text-sm text-blue-800">
                    <p class="font-medium mb-1">{{ modalFeedbackData.question }}</p>
                    <div class="text-xs text-blue-600">
                      Question #{{ modalFeedbackData.question_number }} • 
                      {{ modalFeedbackData.feedbacks.length }} feedback{{ modalFeedbackData.feedbacks.length !== 1 ? 's' : '' }} total
                    </div>
                  </div>
                </div>
              </div>

              <!-- Feedback Content -->
              <div
                v-if="modalFeedbackData && modalFeedbackData.feedbacks && modalFeedbackData.feedbacks.length > 0 && !loadingModalFeedback && !modalFeedbackError"
                class="space-y-6"
              >
                <!-- LLM Prompt Format Preview -->
                <div class="border border-orange-200 rounded-lg">
                  <div class="bg-orange-50 px-4 py-3 border-b border-orange-200">
                    <div class="flex items-center justify-between">
                      <div>
                        <h4 class="text-sm font-medium text-orange-900">
                          LLM Prompt
                        </h4>
                        <!--
                        <p class="text-xs text-orange-700 mt-1">
                          This is exactly how the feedback will appear in the prompt sent to the LLM
                        </p>
                        -->
                      </div>
                      <button
                        @click="copyLLMPromptToClipboard"
                        class="inline-flex items-center px-2 py-1 border border-orange-300 text-xs font-medium rounded text-orange-700 bg-orange-100 hover:bg-orange-200 focus:outline-none focus:ring-1 focus:ring-offset-1 focus:ring-orange-500"
                      >
                        <svg
                          class="h-3 w-3 mr-1"
                          fill="none"
                          stroke="currentColor"
                          viewBox="0 0 24 24"
                        >
                          <path
                            stroke-linecap="round"
                            stroke-linejoin="round"
                            stroke-width="2"
                            d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"
                          />
                        </svg>
                        Copy
                      </button>
                    </div>
                  </div>
                  <div class="p-4">
                    <pre class="text-sm text-gray-800 whitespace-pre-wrap font-mono bg-gray-50 p-4 rounded border overflow-auto max-h-80">{{ formatFeedbackForLLM() }}</pre>
                  </div>
                </div>

                <!-- Individual Feedback Details -->
                <!--
                <div class="border border-gray-200 rounded-lg">
                  <div class="bg-gray-50 px-4 py-3 border-b border-gray-200">
                    <h4 class="text-sm font-medium text-gray-900">
                      Individual Feedback Details
                    </h4>
                    <p class="text-xs text-gray-600 mt-1">
                      Detailed view of each feedback entry with session information
                    </p>
                  </div>
                  <div class="p-4 space-y-4 max-h-96 overflow-y-auto">
                    <div
                      v-for="(feedback, index) in modalFeedbackData.feedbacks"
                      :key="feedback.feedback_uuid || index"
                      class="border rounded-lg p-4"
                      :class="
                        feedback.isFromOtherSession
                          ? 'bg-blue-50 border-blue-200'
                          : 'bg-green-50 border-green-200'
                      "
                    >
                      <div
                        v-if="feedback.session_info"
                        class="mb-3 pb-2 border-b"
                        :class="
                          feedback.isFromOtherSession
                            ? 'border-blue-300'
                            : 'border-green-300'
                        "
                      >
                        <div class="flex items-center justify-between">
                          <div class="flex items-center space-x-2 text-xs">
                            <span
                              class="font-medium"
                              :class="
                                feedback.isFromOtherSession
                                  ? 'text-blue-800'
                                  : 'text-green-800'
                              "
                            >
                              Session:
                            </span>
                            <span
                              :class="
                                feedback.isFromOtherSession
                                  ? 'text-blue-700'
                                  : 'text-green-700'
                              "
                            >
                              {{ feedback.session_info.session_name || feedback.session_info.session_uuid }}
                            </span>
                            <span
                              :class="
                                feedback.isFromOtherSession
                                  ? 'text-blue-600'
                                  : 'text-green-600'
                              "
                            >
                              •
                            </span>
                            <span
                              :class="
                                feedback.isFromOtherSession
                                  ? 'text-blue-600'
                                  : 'text-green-600'
                              "
                            >
                              {{ feedback.session_info.test_document_filename }}
                            </span>
                            <span
                              :class="
                                feedback.isFromOtherSession
                                  ? 'text-blue-600'
                                  : 'text-green-600'
                              "
                            >
                              •
                            </span>
                            <span
                              :class="
                                feedback.isFromOtherSession
                                  ? 'text-blue-600'
                                  : 'text-green-600'
                              "
                            >
                              {{ formatDate(feedback.session_info.created_at) }}
                            </span>
                          </div>
                          <span
                            class="text-xs px-2 py-1 rounded font-medium"
                            :class="
                              feedback.isFromOtherSession
                                ? 'bg-blue-100 text-blue-800 border border-blue-300'
                                : 'bg-green-100 text-green-800 border border-green-300'
                            "
                          >
                            {{ feedback.isFromOtherSession ? "Other Session" : "Current Session" }}
                          </span>
                        </div>
                      </div>

                      <div class="flex items-start justify-between mb-2">
                        <div class="flex items-center space-x-2">
                          <span
                            class="text-xs font-medium"
                            :class="
                              feedback.isFromOtherSession
                                ? 'text-blue-800'
                                : 'text-green-800'
                            "
                          >
                            Round {{ feedback.feedback_round }}
                          </span>
                          <span
                            class="text-xs px-1.5 py-0.5 rounded"
                            :class="
                              feedback.isFromOtherSession
                                ? 'bg-blue-200 text-blue-700'
                                : 'bg-green-200 text-green-700'
                            "
                          >
                            {{ feedback.improvement_priority }}
                          </span>
                        </div>
                        <span
                          class="text-xs"
                          :class="
                            feedback.isFromOtherSession
                              ? 'text-blue-600'
                              : 'text-green-600'
                          "
                        >
                          {{ formatDate(feedback.created_at) }}
                        </span>
                      </div>
                      
                      <div class="mb-2">
                        <p
                          class="text-sm mb-1"
                          :class="
                            feedback.isFromOtherSession
                              ? 'text-blue-800'
                              : 'text-green-800'
                          "
                        >
                          {{ feedback.feedback_text }}
                        </p>
                        <div
                          v-if="feedback.suggested_answer"
                          class="text-xs"
                          :class="
                            feedback.isFromOtherSession
                              ? 'text-blue-700'
                              : 'text-green-700'
                          "
                        >
                          <strong>Suggested Answer:</strong>
                          {{ feedback.suggested_answer }}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
                -->
              </div>

              <!-- No Feedback State -->
              <div
                v-if="modalFeedbackData && modalFeedbackData.feedbacks && modalFeedbackData.feedbacks.length === 0 && !loadingModalFeedback && !modalFeedbackError"
                class="text-center py-8"
              >
                <svg
                  class="mx-auto h-12 w-12 text-gray-400"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M7 8h10m0 0V6a2 2 0 00-2-2H9a2 2 0 00-2 2v2m0 0v10a2 2 0 002 2h6a2 2 0 002-2V8M9 12h6"
                  />
                </svg>
                <h3 class="mt-2 text-sm font-medium text-gray-900">No feedback available</h3>
                <p class="mt-1 text-sm text-gray-500">
                  No feedback has been provided for this question yet.
                </p>
              </div>

              <!-- Modal Actions -->
              <div class="mt-6 flex justify-end space-x-3">
                <button
                  @click="closeFeedbackModal"
                  class="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-yellow-600 hover:bg-yellow-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-yellow-500"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { validationAPI, trainingAPI } from "@/services/api";
import TestSessionManager from "@/components/TestSessionManager.vue";

export default {
  name: "ValidationView",
  components: {
    TestSessionManager,
  },
  data() {
    return {
      // Tab management
      activeTab: "new-test",

      // Existing data properties
      trainingCompleted: false,
      selectedFile: null,
      expectedAnswers: "",
      isAnalyzing: false,
      testResults: null,
      currentSessionId: null,
      testHistory: [],
      currentTestNumber: 1,
      submittingFeedback: false,
      submittingApproval: false,
      validationNotes: "",
      savingFeedbackEdit: false,
      deletingFeedback: false,
      // Feedback history management
      allSessionsFeedbackData: {}, // Cache for all sessions feedback data
      loadingAllSessionsFeedback: {}, // Track loading state for each question

      // Prompt modal management
      showPromptModal: false,
      loadingPrompt: false,
      promptData: null,
      promptError: null,

      // Feedback modal management
      showFeedbackModalState: false,
      loadingModalFeedback: false,
      modalFeedbackData: null,
      modalFeedbackError: null,
    };
  },

  async mounted() {
    await this.checkTrainingStatus();
    await this.loadTestHistory();
  },

  computed: {
    // Sort questions in ascending order by question_number
    sortedQuestions() {
      if (!this.testResults || !this.testResults.test_questions_answers) {
        return [];
      }
      return [...this.testResults.test_questions_answers].sort(
        (a, b) => a.question_number - b.question_number
      );
    },
  },

  methods: {
    // Tab management
    switchToCurrentTest() {
      if (this.currentSessionId) {
        this.activeTab = "current-test";
      }
    },

    startNewTest() {
      this.testResults = null;
      this.currentSessionId = null;
      this.selectedFile = null;
      this.expectedAnswers = "";
      this.validationNotes = "";
      this.activeTab = "new-test";
      // Reset file input
      if (this.$refs.fileInput) {
        this.$refs.fileInput.value = "";
      }
    },

    async viewSessionDetails(sessionId) {
      try {
        // Load session details from the database
        const sessionDetails = await validationAPI.getSessionDetails(sessionId);

        // Convert session details to the format expected by the component
        this.testResults = {
          test_session_id: sessionDetails.session_info.session_id,
          test_document_filename:
            sessionDetails.session_info.test_document_filename,
          test_questions_answers: sessionDetails.questions_and_answers
            .map((qa) => ({
              question_number: qa.question_number,
              question: qa.question,
              ai_answer: qa.ai_answer,
              expected_answer: qa.expected_answer,
              confidence: qa.confidence,
              accuracy_score: qa.accuracy_score,
              feedback_provided: qa.feedback_provided,
              feedback_history: (qa.feedback_history || []).map((fb) => ({
                ...fb,
                isEditing: false,
              })),
              current_feedback_round: qa.current_feedback_round,
              showFeedbackForm: false,
              feedbackText: "",
              suggestedAnswer: "",
              priority: "medium",
            }))
            .sort((a, b) => a.question_number - b.question_number),
          analysis_timestamp: sessionDetails.session_info.created_at,
          total_questions: sessionDetails.session_info.total_questions,
          overall_accuracy: sessionDetails.session_info.overall_accuracy,
          processing_time: sessionDetails.session_info.processing_time,
          validation_status: sessionDetails.session_info.validation_status,
        };

        this.currentSessionId = sessionId;
        this.activeTab = "current-test";

        // Load all sessions feedback for each question
        for (const qa of this.testResults.test_questions_answers) {
          await this.loadAllSessionsFeedback(qa);
        }
      } catch (error) {
        console.error("Error loading session details:", error);
        alert("Failed to load session details. Please try again.");
      }
    },

    // Existing methods (keeping all the existing validation functionality)
    async checkTrainingStatus() {
      try {
        const status = await trainingAPI.getTrainingStatus();
        this.trainingCompleted = status.completed;
      } catch (error) {
        console.error("Error checking training status:", error);
      }
    },

    async loadTestHistory() {
      try {
        // Load test sessions from the database
        const response = await validationAPI.getTestSessions({ limit: 100 });

        // Map API response to the expected format for testHistory
        this.testHistory = response.sessions
          .map((session, index) => ({
            testNumber: response.sessions.length - index, // Most recent gets highest number
            test_session_id: session.session_id,
            document_filename: session.test_document_filename,
            timestamp: session.created_at,
            total_questions: session.total_questions,
            overall_accuracy: session.overall_accuracy,
            validation_status: session.validation_status,
          }))
          .reverse(); // Reverse to show most recent first

        this.currentTestNumber = this.testHistory.length + 1;
      } catch (error) {
        console.error("Error loading test history from API:", error);
        // Fallback to localStorage if API fails
        const history = localStorage.getItem("testValidationHistory");
        if (history) {
          this.testHistory = JSON.parse(history);
          this.currentTestNumber = this.testHistory.length + 1;
        }
      }
    },

    handleFileSelect(event) {
      this.selectedFile = event.target.files[0];
    },

    async uploadTestDocument() {
      if (!this.selectedFile) return;

      try {
        this.isAnalyzing = true;

        const formData = new FormData();
        formData.append("file", this.selectedFile);

        if (this.expectedAnswers.trim()) {
          try {
            JSON.parse(this.expectedAnswers); // Validate JSON
            formData.append("expected_answers", this.expectedAnswers);
          } catch (e) {
            alert("Invalid JSON format for expected answers");
            return;
          }
        }

        const result = await validationAPI.uploadTestDocument(formData);
        this.currentSessionId = result.test_session_id;

        if (result.completed) {
          this.testResults = result.test_results;
          this.prepareTestResults();
          this.activeTab = "current-test";
          this.saveToHistory();
        } else {
          await this.pollForResults(result.test_session_id);
        }
      } catch (error) {
        console.error("Error uploading test document:", error);
        alert("Failed to upload test document. Please try again.");
      } finally {
        this.isAnalyzing = false;
      }
    },

    async pollForResults(sessionId) {
      const maxAttempts = 30;
      let attempts = 0;

      const poll = async () => {
        try {
          const status = await validationAPI.getTestStatus(sessionId);

          if (status.completed) {
            this.testResults = status.test_results;
            this.prepareTestResults();
            this.activeTab = "current-test";
            this.saveToHistory();
          } else if (attempts < maxAttempts) {
            attempts++;
            setTimeout(poll, 2000);
          } else {
            alert(
              "Test analysis is taking longer than expected. Please check the session management tab."
            );
          }
        } catch (error) {
          console.error("Error polling for results:", error);
        }
      };

      setTimeout(poll, 2000);
    },

    async prepareTestResults() {
      if (this.testResults && this.testResults.test_questions_answers) {
        // Sort questions by question number in ascending order
        this.testResults.test_questions_answers.sort(
          (a, b) => a.question_number - b.question_number
        );

        for (const qa of this.testResults.test_questions_answers) {
          qa.showFeedbackForm = false;
          qa.feedbackText = "";
          qa.suggestedAnswer = "";
          qa.priority = "medium";

          // Initialize editing state for feedback history
          if (qa.feedback_history) {
            qa.feedback_history.forEach((feedback) => {
              feedback.isEditing = false;
            });
          }

          // Automatically load all sessions feedback for each question
          await this.loadAllSessionsFeedback(qa);
        }
      }
    },

    async submitFeedback(qa) {
      if (!qa.feedbackText.trim()) return;

      try {
        this.submittingFeedback = true;

        const feedbackRequest = {
          test_session_id: this.currentSessionId,
          question_number: qa.question_number,
          feedback_text: qa.feedbackText,
          suggested_answer: qa.suggestedAnswer || null,
          improvement_priority: qa.priority,
        };

        const response = await validationAPI.provideFeedback(feedbackRequest);

        // Add feedback to the local feedback history
        if (!qa.feedback_history) {
          qa.feedback_history = [];
        }

        qa.feedback_history.push({
          feedback_uuid: response.feedback_uuid, // Include the UUID from response
          feedback_text: qa.feedbackText,
          suggested_answer: qa.suggestedAnswer,
          improvement_priority: qa.priority,
          created_at: new Date().toISOString(),
          feedback_round: qa.current_feedback_round + 1,
          isEditing: false, // Initialize editing state
        });

        qa.current_feedback_round += 1;
        qa.feedback_provided = true;
        qa.showFeedbackForm = false;
        qa.feedbackText = "";
        qa.suggestedAnswer = "";
        qa.priority = "medium";
      } catch (error) {
        console.error("Error submitting feedback:", error);
        alert("Failed to submit feedback. Please try again.");
      } finally {
        this.submittingFeedback = false;
      }
    },

    async approveValidation(approved) {
      try {
        this.submittingApproval = true;

        const approvalRequest = {
          test_session_id: this.currentSessionId,
          approved: approved,
          feedback_notes: this.validationNotes || null,
        };

        const result = await validationAPI.approveValidation(approvalRequest);

        if (approved && result.validation_approved) {
          alert(
            "Validation approved! You can now proceed to document analysis."
          );
          this.$router.push("/analysis");
        } else {
          alert(
            "Validation marked as needing improvement. You can provide more feedback or start a new test."
          );
        }

        // Update the test result status
        if (this.testResults) {
          this.testResults.validation_status = result.validation_status;
        }
      } catch (error) {
        console.error("Error submitting approval:", error);
        alert("Failed to submit approval. Please try again.");
      } finally {
        this.submittingApproval = false;
      }
    },

    saveToHistory() {
      if (this.testResults) {
        const historyItem = {
          testNumber: this.currentTestNumber,
          test_session_id: this.currentSessionId,
          document_filename: this.testResults.test_document_filename,
          timestamp: new Date().toISOString(),
          total_questions: this.testResults.total_questions,
          overall_accuracy: this.testResults.overall_accuracy,
          validation_status: this.testResults.validation_status || "pending",
        };

        this.testHistory.push(historyItem);
        this.currentTestNumber++;

        localStorage.setItem(
          "testValidationHistory",
          JSON.stringify(this.testHistory)
        );
      }
    },

    async loadTestFromHistory(historyItem) {
      if (historyItem.test_session_id) {
        await this.viewSessionDetails(historyItem.test_session_id);
      } else {
        alert("This test session is no longer available.");
      }
    },

    // Feedback management methods
    startEditFeedback(feedback) {
      // Set edit mode and initialize edit fields
      feedback.isEditing = true;
      feedback.editFeedbackText = feedback.feedback_text;
      feedback.editSuggestedAnswer = feedback.suggested_answer || "";
      feedback.editPriority = feedback.improvement_priority;
    },

    cancelFeedbackEdit(feedback) {
      // Exit edit mode and clear edit fields
      feedback.isEditing = false;
      delete feedback.editFeedbackText;
      delete feedback.editSuggestedAnswer;
      delete feedback.editPriority;
    },

    async saveFeedbackEdit(feedback, qa) {
      if (!feedback.editFeedbackText.trim()) return;

      const isFromOtherSession =
        feedback.session_info &&
        feedback.session_info.session_uuid !== this.currentSessionId;

      try {
        this.savingFeedbackEdit = true;

        const updateRequest = {
          feedback_uuid: feedback.feedback_uuid,
          feedback_text: feedback.editFeedbackText,
          suggested_answer: feedback.editSuggestedAnswer || null,
          improvement_priority: feedback.editPriority,
        };

        const response = await validationAPI.updateFeedback(updateRequest);

        if (response.updated) {
          // Update the local feedback object
          feedback.feedback_text = feedback.editFeedbackText;
          feedback.suggested_answer = feedback.editSuggestedAnswer;
          feedback.improvement_priority = feedback.editPriority;

          // If editing feedback from current session, also update the current session data
          if (!isFromOtherSession && qa.feedback_history) {
            const currentSessionFeedback = qa.feedback_history.find(
              (f) => f.feedback_uuid === feedback.feedback_uuid
            );
            if (currentSessionFeedback) {
              currentSessionFeedback.feedback_text = feedback.editFeedbackText;
              currentSessionFeedback.suggested_answer =
                feedback.editSuggestedAnswer;
              currentSessionFeedback.improvement_priority =
                feedback.editPriority;
            }
          }

          // Update all-sessions feedback data if it exists
          const questionKey = `q_${qa.question_number}`;
          if (this.allSessionsFeedbackData[questionKey]) {
            const allSessionsFeedback = this.allSessionsFeedbackData[
              questionKey
            ].find((f) => f.feedback_uuid === feedback.feedback_uuid);
            if (allSessionsFeedback) {
              allSessionsFeedback.feedback_text = feedback.editFeedbackText;
              allSessionsFeedback.suggested_answer =
                feedback.editSuggestedAnswer;
              allSessionsFeedback.improvement_priority = feedback.editPriority;
            }
          }

          // Exit edit mode
          this.cancelFeedbackEdit(feedback);

          const sessionInfo = isFromOtherSession
            ? ` in session "${
                feedback.session_info.session_name ||
                feedback.session_info.session_uuid
              }"`
            : "";
          alert(`Feedback updated successfully${sessionInfo}`);
        } else {
          alert("Failed to update feedback");
        }
      } catch (error) {
        console.error("Error updating feedback:", error);
        alert("Failed to update feedback. Please try again.");
      } finally {
        this.savingFeedbackEdit = false;
      }
    },

    async deleteFeedback(feedback, qa) {
      const isFromOtherSession =
        feedback.session_info &&
        feedback.session_info.session_uuid !== this.currentSessionId;

      const confirmMessage = isFromOtherSession
        ? "Are you sure you want to delete this feedback from another session? This action cannot be undone and will affect that session."
        : "Are you sure you want to delete this feedback? This action cannot be undone.";

      if (!confirm(confirmMessage)) {
        return;
      }

      try {
        this.deletingFeedback = true;

        const deleteRequest = {
          feedback_uuid: feedback.feedback_uuid,
        };

        const response = await validationAPI.deleteFeedback(deleteRequest);

        if (response.deleted) {
          // Handle deletion from current session feedback
          if (!isFromOtherSession) {
            const index = qa.feedback_history.findIndex(
              (f) => f.feedback_uuid === feedback.feedback_uuid
            );
            if (index > -1) {
              qa.feedback_history.splice(index, 1);
            }

            // Update feedback status if no feedback left in current session
            if (qa.feedback_history.length === 0) {
              qa.feedback_provided = false;
              qa.current_feedback_round = 0;
            }
          }

          // Handle deletion from all-sessions feedback data
          const questionKey = `q_${qa.question_number}`;
          if (this.allSessionsFeedbackData[questionKey]) {
            const allSessionsIndex = this.allSessionsFeedbackData[
              questionKey
            ].findIndex((f) => f.feedback_uuid === feedback.feedback_uuid);
            if (allSessionsIndex > -1) {
              this.allSessionsFeedbackData[questionKey].splice(
                allSessionsIndex,
                1
              );
            }
          }

          // Refresh the all sessions feedback data to ensure consistency
          await this.refreshAllSessionsFeedback(qa);

          const sessionInfo = isFromOtherSession
            ? ` from session "${
                feedback.session_info.session_name ||
                feedback.session_info.session_uuid
              }"`
            : "";
          alert(`Feedback deleted successfully${sessionInfo}`);
        } else {
          alert("Failed to delete feedback");
        }
      } catch (error) {
        console.error("Error deleting feedback:", error);
        alert("Failed to delete feedback. Please try again.");
      } finally {
        this.deletingFeedback = false;
      }
    },

    // Utility methods
    getStepClass(step) {
      const completed = this.testResults && step <= 2;
      const current = !this.testResults && step === 1;

      if (completed) {
        return "bg-green-500 text-white";
      } else if (current) {
        return "bg-blue-500 text-white";
      } else {
        return "bg-gray-200 text-gray-600";
      }
    },

    getAccuracyClass(accuracy) {
      if (accuracy >= 0.9) return "text-green-600";
      if (accuracy >= 0.7) return "text-yellow-600";
      return "text-red-600";
    },

    formatDate(dateString) {
      if (!dateString) return "N/A";
      return new Date(dateString).toLocaleDateString();
    },

    // Feedback history methods (simplified - always show all sessions)

    async loadAllSessionsFeedback(qa) {
      const questionKey = `q_${qa.question_number}`;

      // If already loading, don't start another load
      if (this.loadingAllSessionsFeedback[questionKey]) {
        return;
      }

      // If already loaded and not null (refresh sets it to null), don't reload
      if (
        this.allSessionsFeedbackData[questionKey] !== null &&
        this.allSessionsFeedbackData[questionKey] !== undefined
      ) {
        return;
      }

      try {
        this.loadingAllSessionsFeedback = {
          ...this.loadingAllSessionsFeedback,
          [questionKey]: true,
        };

        const response = await validationAPI.getQuestionFeedbackHistory(
          qa.question
        );

        // Add isEditing property to all feedback entries
        const feedbackWithEditState = (response.feedback_history || []).map(
          (feedback) => ({
            ...feedback,
            isEditing: false,
          })
        );

        this.allSessionsFeedbackData = {
          ...this.allSessionsFeedbackData,
          [questionKey]: feedbackWithEditState,
        };
      } catch (error) {
        console.error("Error loading all sessions feedback:", error);
        alert(
          "Failed to load feedback history from all sessions. Please try again."
        );
      } finally {
        this.loadingAllSessionsFeedback = {
          ...this.loadingAllSessionsFeedback,
          [questionKey]: false,
        };
      }
    },

    // Get all feedback to display (always shows all sessions)
    getAllFeedbackToDisplay(qa) {
      const questionKey = `q_${qa.question_number}`;
      const currentSessionFeedback = qa.feedback_history || [];
      const allSessionsFeedback =
        this.allSessionsFeedbackData[questionKey] || [];

      // Create a combined list with session markers
      const combinedFeedback = [];

      // Add current session feedback with current marker (maintain object references)
      currentSessionFeedback.forEach((feedback) => {
        // Set the session marker directly on the original object to maintain reactivity
        if (!feedback.hasOwnProperty('isFromOtherSession')) {
          feedback.isFromOtherSession = false;
        }
        combinedFeedback.push(feedback);
      });

      // Add other sessions feedback (exclude current session feedback to avoid duplicates)
      allSessionsFeedback.forEach((feedback) => {
        // Check if this feedback is already in current session
        const isDuplicate = currentSessionFeedback.some(
          (currentFeedback) =>
            currentFeedback.feedback_uuid === feedback.feedback_uuid
        );

        if (!isDuplicate) {
          // Set the session marker directly on the original object to maintain reactivity
          if (!feedback.hasOwnProperty('isFromOtherSession')) {
            feedback.isFromOtherSession = true;
          }
          combinedFeedback.push(feedback);
        }
      });

      // Sort by created_at date (newest first)
      return combinedFeedback.sort(
        (a, b) => new Date(b.created_at) - new Date(a.created_at)
      );
    },

    // Get feedback to display based on toggle state (deprecated but kept for compatibility)
    getFeedbackToDisplay(qa) {
      return this.getAllFeedbackToDisplay(qa);
    },

    // Check if loading all sessions feedback for a question
    isLoadingAllSessionsFeedback(qa) {
      const questionKey = `q_${qa.question_number}`;
      return this.loadingAllSessionsFeedback[questionKey] || false;
    },

    // Refresh all sessions feedback data
    async refreshAllSessionsFeedback(qa) {
      const questionKey = `q_${qa.question_number}`;

      // Clear existing data to force refresh
      this.allSessionsFeedbackData = {
        ...this.allSessionsFeedbackData,
        [questionKey]: null,
      };

      // Reload the data
      await this.loadAllSessionsFeedback(qa);
    },

    // Prompt modal methods
    async showPrompt() {
      this.showPromptModal = true;
      this.loadingPrompt = true;
      this.promptError = null;
      this.promptData = null;

      try {
        // Get the current test document filename if available
        const filename = this.testResults?.test_document_filename || null;

        this.promptData = await trainingAPI.getTestPrompt(filename);
      } catch (error) {
        console.error("Error loading prompt:", error);
        this.promptError = error.message || "Failed to load prompt";
      } finally {
        this.loadingPrompt = false;
      }
    },

    closePromptModal() {
      this.showPromptModal = false;
      this.promptData = null;
      this.promptError = null;
    },

    async copyPromptToClipboard() {
      if (!this.promptData) return;

      try {
        // Build the full prompt text for copying
        let fullPrompt = "";

        if (this.promptData.training_context) {
          fullPrompt += "=== TRAINING CONTEXT ===\n";
          fullPrompt += this.promptData.training_context + "\n\n";
        }

        if (this.promptData.feedback_context) {
          fullPrompt += "=== FEEDBACK CONTEXT ===\n";
          fullPrompt += this.promptData.feedback_context + "\n\n";
        }

        if (this.promptData.analysis_prompt) {
          fullPrompt += "=== ANALYSIS INSTRUCTIONS ===\n";
          fullPrompt += this.promptData.analysis_prompt + "\n\n";
        }

        if (
          this.promptData.training_messages_info &&
          this.promptData.training_messages_info.length > 0
        ) {
          fullPrompt += "=== TRAINING DOCUMENTS ===\n";
          this.promptData.training_messages_info.forEach((msg) => {
            fullPrompt += `Message #${msg.message_index}: ${msg.message_type} (${msg.content_blocks} content blocks)\n`;
          });
        }

        await navigator.clipboard.writeText(fullPrompt);

        // Show temporary success feedback
        const button = event.target.closest("button");
        const originalText = button.innerHTML;
        button.innerHTML = `
          <svg class="h-4 w-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
          </svg>
          Copied!
        `;

        setTimeout(() => {
          button.innerHTML = originalText;
        }, 2000);
      } catch (error) {
        console.error("Failed to copy to clipboard:", error);
        // Fallback for browsers that don't support clipboard API
        alert(
          "Failed to copy to clipboard. Please select and copy the text manually."
        );
      }
    },

    // Feedback modal methods
    async showFeedbackModal(qa) {
      this.showFeedbackModalState = true;
      this.loadingModalFeedback = true;
      this.modalFeedbackError = null;
      this.modalFeedbackData = null;

      try {
        // Get all feedback for this question
        const response = await validationAPI.getQuestionFeedbackHistory(qa.question);

        // Process the feedback data and mark which ones are from other sessions
        const currentSessionFeedback = qa.feedback_history || [];
        const allSessionsFeedback = response.feedback_history || [];

        // Create a combined list with session markers
        const processedFeedback = [];

        // Add current session feedback with current marker and AI answer
        currentSessionFeedback.forEach((feedback) => {
          processedFeedback.push({
            ...feedback,
            isFromOtherSession: false,
            ai_answer: qa.ai_answer, // Add the current AI answer
          });
        });

        // Add other sessions feedback (exclude current session feedback to avoid duplicates)
        allSessionsFeedback.forEach((feedback) => {
          // Check if this feedback is already in current session
          const isDuplicate = currentSessionFeedback.some(
            (currentFeedback) =>
              currentFeedback.feedback_uuid === feedback.feedback_uuid
          );

          if (!isDuplicate) {
            processedFeedback.push({
              ...feedback,
              isFromOtherSession: true,
              // AI answer should be available from the feedback history response
            });
          }
        });

        // Sort by created_at date (newest first)
        const sortedFeedback = processedFeedback.sort(
          (a, b) => new Date(b.created_at) - new Date(a.created_at)
        );

        this.modalFeedbackData = {
          question: qa.question,
          question_number: qa.question_number,
          current_ai_answer: qa.ai_answer,
          feedbacks: sortedFeedback,
        };
      } catch (error) {
        console.error("Error loading feedback for modal:", error);
        this.modalFeedbackError = error.message || "Failed to load feedback history";
      } finally {
        this.loadingModalFeedback = false;
      }
    },

    closeFeedbackModal() {
      this.showFeedbackModalState = false;
      this.modalFeedbackData = null;
      this.modalFeedbackError = null;
    },

    formatFeedbackForLLM() {
      if (!this.modalFeedbackData || !this.modalFeedbackData.feedbacks || this.modalFeedbackData.feedbacks.length === 0) {
        return "No feedback available for this question.";
      }

      let formattedPrompt = "";
      
      // Process each feedback entry to create the exact LLM prompt format
      this.modalFeedbackData.feedbacks.forEach(feedback => {
        formattedPrompt += `--- Question Type: ${this.modalFeedbackData.question} ---\n`;
        
        // Get the AI answer for this feedback
        let aiAnswer = feedback.ai_answer;
        
        // If no AI answer in feedback, try to get it from session info or use current answer
        if (!aiAnswer && feedback.session_info && feedback.session_info.ai_answer) {
          aiAnswer = feedback.session_info.ai_answer;
        } else if (!aiAnswer) {
          aiAnswer = this.modalFeedbackData.current_ai_answer || "Unknown Answer";
        }
        
        formattedPrompt += `Previous AI Answer: ${aiAnswer}\n`;
        formattedPrompt += `Feedback (${feedback.improvement_priority} priority): ${feedback.feedback_text}`;
        
        // Add suggested answer if available, following the format from your example
        if (feedback.suggested_answer) {
          formattedPrompt += ` Suggested answer: ${feedback.suggested_answer}`;
        }
        
        formattedPrompt += "\n\n";
      });

      return formattedPrompt.trim();
    },

    async copyLLMPromptToClipboard() {
      try {
        const promptText = this.formatFeedbackForLLM();
        await navigator.clipboard.writeText(promptText);

        // Show temporary success feedback
        const button = event.target.closest("button");
        const originalHTML = button.innerHTML;
        button.innerHTML = `
          <svg class="h-3 w-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
          </svg>
          Copied!
        `;

        setTimeout(() => {
          button.innerHTML = originalHTML;
        }, 2000);
      } catch (error) {
        console.error("Failed to copy LLM prompt to clipboard:", error);
        alert("Failed to copy to clipboard. Please select and copy the text manually.");
      }
    },
  },
};
</script>

<style scoped>
/* Component styles */
</style>
