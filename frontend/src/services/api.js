import axios from 'axios'
const isProduction = false
const API_BASE_URL = isProduction ? 'https://willassist.digitaltradingco.co.uk' : 'http://localhost:8000'

// Create axios instance with default configuration
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 0, // 0 means no timeout - requests will never timeout
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`)
    return response
  },
  (error) => {
    console.error('API Error:', error.response?.data || error.message)
    return Promise.reject(error)
  }
)

export const trainingAPI = {
  // Upload single training document
  async uploadDocument(file, documentType) {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('document_type', documentType)
    
    const response = await apiClient.post('/api/training/upload-document', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  // Upload all training documents at once
  async uploadAllDocuments(sampleFile, referenceFile, templateFile) {
    const formData = new FormData()
    formData.append('sample_file', sampleFile)
    formData.append('reference_file', referenceFile)
    formData.append('template_file', templateFile)
    
    const response = await apiClient.post('/api/training/upload-documents', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  // Process training documents
  async processTraining() {
    const response = await apiClient.post('/api/training/process')
    return response.data
  },

  // Get training status
  async getTrainingStatus() {
    const response = await apiClient.get('/api/training/status')
    return response.data
  },

  // Initialize analyzer
  async initializeAnalyzer() {
    const response = await apiClient.post('/api/training/initialize')
    return response.data
  },

  // Reset all training data and context (soft delete)
  async resetTraining() {
    const response = await apiClient.delete('/api/training/reset')
    return response.data
  },

  // Hard reset - completely clear all training data from database and Anthropic
  async hardResetTraining() {
    const response = await apiClient.delete('/api/training/hard-reset')
    return response.data
  },

  // Get test prompt
  async getTestPrompt(filename = null) {
    try {
      const params = filename ? { filename } : {}
      const queryString = Object.keys(params).length > 0 
        ? '?' + new URLSearchParams(params).toString() 
        : ''
      
      const response = await apiClient.get(`/api/training/test-prompt${queryString}`)
      return response.data
    } catch (error) {
      console.error('Error getting test prompt:', error)
      throw error
    }
  },
}

export const analysisAPI = {
  // Upload document for analysis
  async uploadDocument(file) {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await apiClient.post('/api/analysis/upload-document', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  // Process document analysis
  async processDocument(file) {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await apiClient.post('/api/analysis/process', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  // Get analysis results
  async getResults(sessionId) {
    const response = await apiClient.get(`/api/analysis/results/${sessionId}`)
    return response.data
  },

  // Get analysis status
  async getStatus(sessionId) {
    const response = await apiClient.get(`/api/analysis/status/${sessionId}`)
    return response.data
  },

  // Correct an answer
  async correctAnswer(correction) {
    const response = await apiClient.put('/api/analysis/correct-answer', correction)
    return response.data
  },

  // Regenerate an answer
  async regenerateAnswer(request) {
    const response = await apiClient.post('/api/analysis/regenerate-answer', request)
    return response.data
  },

  // Export results
  async exportResults(exportRequest) {
    const response = await apiClient.post('/api/analysis/export', exportRequest)
    return response.data
  },

  // Get active sessions
  async getActiveSessions() {
    const response = await apiClient.get('/api/analysis/sessions')
    return response.data
  },

  // Delete analysis session
  async deleteSession(sessionId) {
    const response = await apiClient.delete(`/api/analysis/session/${sessionId}`)
    return response.data
  },
}

export const healthAPI = {
  // Health check
  async checkHealth() {
    const response = await apiClient.get('/health')
    return response.data
  },

  // Get API info
  async getInfo() {
    const response = await apiClient.get('/')
    return response.data
  },
}

// Chat API
export const chatAPI = {
  // Get chat contexts
  async getChatContexts(params = {}) {
    const response = await apiClient.get('/api/chat/contexts', { params })
    return response.data
  },

  // Get messages for a specific chat context
  async getChatMessages(contextId) {
    const response = await apiClient.get(`/api/chat/contexts/${contextId}/messages`)
    return response.data
  },

  // Get chat context by session ID
  async getChatContextBySession(sessionId) {
    const response = await apiClient.get(`/api/chat/contexts/by-session/${sessionId}`)
    return response.data
  },

  // Get chat statistics
  async getChatStats() {
    const response = await apiClient.get('/api/chat/stats')
    return response.data
  },
}

// Validation API
export const validationAPI = {
  // Upload test document for validation
  async uploadTestDocument(formData) {
    const response = await apiClient.post('/api/training/test-document', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  // Get test validation status
  async getTestStatus(testSessionId) {
    const response = await apiClient.get(`/api/training/test-status/${testSessionId}`)
    return response.data
  },

  // Get detailed test results
  async getTestResults(testSessionId) {
    const response = await apiClient.get(`/api/training/test-results/${testSessionId}`)
    return response.data
  },

  // Provide feedback on test results
  async provideFeedback(feedbackRequest) {
    const response = await apiClient.post('/api/training/provide-feedback', feedbackRequest)
    return response.data
  },

  // Approve or reject validation
  async approveValidation(approvalRequest) {
    const response = await apiClient.post('/api/training/approve-validation', approvalRequest)
    return response.data
  },

  // Check if validation is ready for analysis
  async checkValidationReady() {
    const response = await apiClient.get('/api/training/validation-ready')
    return response.data
  },

  // NEW: Session Management Endpoints
  
  // List test validation sessions with filtering
  async getTestSessions(params = {}) {
    const { limit = 50, offset = 0, statusFilter, validationStatusFilter } = params
    const queryParams = new URLSearchParams({
      limit: limit.toString(),
      offset: offset.toString(),
    })
    
    if (statusFilter) queryParams.append('status_filter', statusFilter)
    if (validationStatusFilter) queryParams.append('validation_status_filter', validationStatusFilter)
    
    const response = await apiClient.get(`/api/training/test-sessions?${queryParams}`)
    return response.data
  },

  // Get test validation statistics
  async getTestStatistics() {
    const response = await apiClient.get('/api/training/test-statistics')
    return response.data
  },

  // Get detailed session information
  async getSessionDetails(testSessionId, includeFeedback = true) {
    const response = await apiClient.get(`/api/training/test-session-details/${testSessionId}?include_feedback=${includeFeedback}`)
    return response.data
  },

  // Delete a test validation session
  async deleteTestSession(testSessionId) {
    const response = await apiClient.delete(`/api/training/test-session/${testSessionId}`)
    return response.data
  },

  // Helper functions for session management

  // Get sessions by status
  async getSessionsByStatus(status) {
    return this.getTestSessions({ statusFilter: status })
  },

  // Get sessions by validation status
  async getSessionsByValidationStatus(validationStatus) {
    return this.getTestSessions({ validationStatusFilter: validationStatus })
  },

  // Get approved sessions
  async getApprovedSessions() {
    return this.getSessionsByValidationStatus('approved')
  },

  // Get pending sessions
  async getPendingSessions() {
    return this.getSessionsByValidationStatus('pending')
  },

  // Get sessions that need improvement
  async getSessionsNeedingImprovement() {
    return this.getSessionsByValidationStatus('needs_improvement')
  },

  // NEW: Feedback Management Endpoints
  
  // Update an existing feedback entry
  async updateFeedback(feedbackUpdateRequest) {
    const response = await apiClient.put('/api/training/feedback', feedbackUpdateRequest)
    return response.data
  },

  // Delete a feedback entry
  async deleteFeedback(feedbackDeleteRequest) {
    const response = await apiClient.delete('/api/training/feedback', {
      data: feedbackDeleteRequest
    })
    return response.data
  },

  // Get detailed feedback information
  async getFeedbackDetails(feedbackUuid) {
    const response = await apiClient.get(`/api/training/feedback/${feedbackUuid}`)
    return response.data
  },

  // Get all feedback history for a specific question across all sessions
  async getQuestionFeedbackHistory(question) {
    const response = await apiClient.get('/api/training/question-feedback-history', {
      params: { question }
    })
    return response.data
  },

  // Get completed sessions
  async getCompletedSessions() {
    return this.getSessionsByStatus('completed')
  },

  // Get processing sessions
  async getProcessingSessions() {
    return this.getSessionsByStatus('processing')
  },

  // Get failed sessions
  async getFailedSessions() {
    return this.getSessionsByStatus('failed')
  },
}

export default apiClient 