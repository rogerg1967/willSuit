import { defineStore } from 'pinia'
import { analysisAPI } from '../services/api.js'

export const useAnalysisStore = defineStore('analysis', {
  state: () => ({
    // Current analysis session
    currentSession: null,
    currentDocument: null,
    
    // Analysis results
    analysisResults: null,
    questionsAnswers: [],
    
    // Analysis status
    analysisStatus: {
      session_id: '',
      status: 'not_started', // not_started, processing, completed, failed
      message: '',
      progress: 0,
      completed: false,
    },
    
    // Loading states
    isAnalyzing: false,
    isUploading: false,
    isCorrectingAnswer: false,
    isRegeneratingAnswer: false,
    isExporting: false,
    
    // Edit mode for answers
    editingAnswers: {},
    
    // Active sessions
    activeSessions: [],
    
    // Error handling
    errors: [],
    
    // Export options
    exportOptions: {
      format: 'json',
      includeSourceContext: true,
    },
  }),

  getters: {
    hasResults: (state) => {
      return state.analysisResults && state.questionsAnswers.length > 0
    },
    
    totalQuestions: (state) => {
      return state.questionsAnswers.length
    },
    
    answeredQuestions: (state) => {
      return state.questionsAnswers.filter(qa => qa.answer && qa.answer.trim()).length
    },
    
    completionPercentage: (state) => {
      if (state.totalQuestions === 0) return 0
      return Math.round((state.answeredQuestions / state.totalQuestions) * 100)
    },
    
    hasErrors: (state) => {
      return state.errors.length > 0
    },
    
    canExport: (state) => {
      return state.hasResults && !state.isExporting
    },
    
    isEditingAny: (state) => {
      return Object.keys(state.editingAnswers).length > 0
    },
    
    averageConfidence: (state) => {
      if (state.questionsAnswers.length === 0) return 0
      const confidences = state.questionsAnswers
        .filter(qa => qa.confidence !== null && qa.confidence !== undefined)
        .map(qa => qa.confidence)
      
      if (confidences.length === 0) return 0
      return confidences.reduce((sum, conf) => sum + conf, 0) / confidences.length
    },
  },

  actions: {
    // Clear all errors
    clearErrors() {
      this.errors = []
    },
    
    // Add error
    addError(error) {
      this.errors.push({
        id: Date.now(),
        message: error,
        timestamp: new Date().toISOString(),
      })
    },
    
    // Remove error
    removeError(errorId) {
      this.errors = this.errors.filter(error => error.id !== errorId)
    },
    
    // Upload document for analysis
    async uploadDocumentForAnalysis(file) {
      try {
        this.clearErrors()
        this.isUploading = true
        this.isAnalyzing = true
        
        // Validate file
        if (!file.name.toLowerCase().endsWith('.pdf')) {
          throw new Error('File must be a PDF')
        }
        
        const maxSize = 10 * 1024 * 1024 // 10MB
        if (file.size > maxSize) {
          throw new Error('File size must be less than 10MB')
        }
        
        // Store document info
        this.currentDocument = {
          file,
          filename: file.name,
          size: file.size,
          uploadedAt: new Date().toISOString(),
        }
        
        // Upload and analyze document
        const response = await analysisAPI.uploadDocument(file)
        
        // Update analysis status
        this.analysisStatus = response
        this.currentSession = response.session_id
        
        // If analysis completed immediately, get results
        if (response.completed && response.results) {
          this.analysisResults = response.results
          this.questionsAnswers = response.results.questions_answers || []
        }
        
        this.isUploading = false
        
        // Continue polling for results if not completed
        if (!response.completed && response.session_id) {
          this.pollAnalysisStatus(response.session_id)
        } else {
          this.isAnalyzing = false
        }
        
        return response
        
      } catch (error) {
        this.addError(`Failed to upload document: ${error.message}`)
        this.isUploading = false
        this.isAnalyzing = false
        throw error
      }
    },
    
    // Poll analysis status
    async pollAnalysisStatus(sessionId) {
      try {
        const maxPolls = Number.MAX_SAFE_INTEGER // Never timeout - poll indefinitely
        let pollCount = 0
        
        const poll = async () => {
          // Removed timeout check - will poll indefinitely
          
          try {
            const status = await analysisAPI.getStatus(sessionId)
            this.analysisStatus = status
            
            if (status.completed) {
              this.isAnalyzing = false
              
              if (status.results) {
                this.analysisResults = status.results
                this.questionsAnswers = status.results.questions_answers || []
              } else {
                // Get results separately
                await this.getAnalysisResults(sessionId)
              }
            } else if (status.status === 'failed') {
              this.addError(`Analysis failed: ${status.message}`)
              this.isAnalyzing = false
            } else {
              // Continue polling
              pollCount++
              setTimeout(poll, 10000) // Poll every 10 seconds
            }
          } catch (error) {
            console.error('Polling error:', error)
            pollCount++
            setTimeout(poll, 10000)
          }
        }
        
        // Start polling
        setTimeout(poll, 2000) // Initial delay of 2 seconds
        
      } catch (error) {
        this.addError(`Failed to poll analysis status: ${error.message}`)
        this.isAnalyzing = false
      }
    },
    
    // Get analysis results
    async getAnalysisResults(sessionId) {
      try {
        const results = await analysisAPI.getResults(sessionId)
        this.analysisResults = results
        this.questionsAnswers = results.questions_answers || []
        return results
      } catch (error) {
        this.addError(`Failed to get analysis results: ${error.message}`)
        throw error
      }
    },
    
    // Start editing an answer
    startEditingAnswer(questionNumber) {
      const qa = this.questionsAnswers.find(qa => qa.question_number === questionNumber)
      if (qa) {
        this.editingAnswers[questionNumber] = {
          originalAnswer: qa.answer,
          editedAnswer: qa.answer,
          correctionPrompt: '',
        }
      }
    },
    
    // Cancel editing an answer
    cancelEditingAnswer(questionNumber) {
      delete this.editingAnswers[questionNumber]
    },
    
    // Update edited answer text
    updateEditedAnswer(questionNumber, newAnswer) {
      if (this.editingAnswers[questionNumber]) {
        this.editingAnswers[questionNumber].editedAnswer = newAnswer
      }
    },
    
    // Update correction prompt
    updateCorrectionPrompt(questionNumber, prompt) {
      if (this.editingAnswers[questionNumber]) {
        this.editingAnswers[questionNumber].correctionPrompt = prompt
      }
    },
    
    // Correct an answer
    async correctAnswer(questionNumber, correctionPrompt, currentAnswer) {
      try {
        this.isCorrectingAnswer = true
        
        const correction = {
          session_id: this.currentSession,
          question_number: questionNumber,
          correction_prompt: correctionPrompt,
          current_answer: currentAnswer,
        }
        
        const response = await analysisAPI.correctAnswer(correction)
        
        // Update the answer in questionsAnswers
        const qaIndex = this.questionsAnswers.findIndex(qa => qa.question_number === questionNumber)
        if (qaIndex !== -1) {
          this.questionsAnswers[qaIndex].answer = response.corrected_answer
        }
        
        // Clear editing state
        delete this.editingAnswers[questionNumber]
        
        this.isCorrectingAnswer = false
        return response
        
      } catch (error) {
        this.addError(`Failed to correct answer: ${error.message}`)
        this.isCorrectingAnswer = false
        throw error
      }
    },
    
    // Regenerate an answer
    async regenerateAnswer(questionNumber, additionalContext = null) {
      try {
        this.isRegeneratingAnswer = true
        
        const request = {
          session_id: this.currentSession,
          question_number: questionNumber,
          additional_context: additionalContext,
        }
        
        const response = await analysisAPI.regenerateAnswer(request)
        
        // Update the answer in questionsAnswers
        const qaIndex = this.questionsAnswers.findIndex(qa => qa.question_number === questionNumber)
        if (qaIndex !== -1) {
          this.questionsAnswers[qaIndex].answer = response.new_answer
        }
        
        // Clear editing state
        delete this.editingAnswers[questionNumber]
        
        this.isRegeneratingAnswer = false
        return response
        
      } catch (error) {
        this.addError(`Failed to regenerate answer: ${error.message}`)
        this.isRegeneratingAnswer = false
        throw error
      }
    },
    
    // Export results
    async exportResults(format = null, includeSourceContext = null) {
      try {
        this.isExporting = true
        
        const exportRequest = {
          session_id: this.currentSession,
          format: format || this.exportOptions.format,
          include_source_context: includeSourceContext !== null ? includeSourceContext : this.exportOptions.includeSourceContext,
        }
        
        const response = await analysisAPI.exportResults(exportRequest)
        
        this.isExporting = false
        return response
        
      } catch (error) {
        this.addError(`Failed to export results: ${error.message}`)
        this.isExporting = false
        throw error
      }
    },
    
    // Get active sessions
    async getActiveSessions() {
      try {
        const response = await analysisAPI.getActiveSessions()
        this.activeSessions = response.active_sessions || []
        return response
      } catch (error) {
        this.addError(`Failed to get active sessions: ${error.message}`)
        throw error
      }
    },
    
    // Delete session
    async deleteSession(sessionId) {
      try {
        await analysisAPI.deleteSession(sessionId)
        
        // Remove from active sessions
        this.activeSessions = this.activeSessions.filter(session => session.session_id !== sessionId)
        
        // Clear current session if it was deleted
        if (this.currentSession === sessionId) {
          this.reset()
        }
        
      } catch (error) {
        this.addError(`Failed to delete session: ${error.message}`)
        throw error
      }
    },
    
    // Load existing session
    async loadSession(sessionId) {
      try {
        // Get analysis results
        const results = await this.getAnalysisResults(sessionId)
        
        // Get analysis status
        const status = await analysisAPI.getStatus(sessionId)
        
        this.currentSession = sessionId
        this.analysisStatus = status
        this.analysisResults = results
        this.questionsAnswers = results.questions_answers || []
        
        // Find the document info from active sessions
        const session = this.activeSessions.find(s => s.session_id === sessionId)
        if (session) {
          this.currentDocument = {
            filename: session.document_filename,
            uploadedAt: session.start_time,
          }
        }
        
      } catch (error) {
        this.addError(`Failed to load session: ${error.message}`)
        throw error
      }
    },
    
    // Reset store
    reset() {
      this.currentSession = null
      this.currentDocument = null
      this.analysisResults = null
      this.questionsAnswers = []
      
      this.analysisStatus = {
        session_id: '',
        status: 'not_started',
        message: '',
        progress: 0,
        completed: false,
      }
      
      this.isAnalyzing = false
      this.isUploading = false
      this.isCorrectingAnswer = false
      this.isRegeneratingAnswer = false
      this.isExporting = false
      
      this.editingAnswers = {}
      this.errors = []
    },
    
    // Set export options
    setExportOptions(options) {
      this.exportOptions = { ...this.exportOptions, ...options }
    },
  },
}) 