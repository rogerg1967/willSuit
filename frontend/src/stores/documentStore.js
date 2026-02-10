import { defineStore } from 'pinia'
import { trainingAPI } from '../services/api.js'

export const useDocumentStore = defineStore('document', {
  state: () => ({
    // Training documents
    trainingDocuments: {
      sample: null,
      reference: null,
      template: null,
    },
    
    // Upload progress
    uploadProgress: {
      sample: 0,
      reference: 0,
      template: 0,
    },
    
    // Upload status
    uploadStatus: {
      sample: 'pending', // pending, uploading, completed, error
      reference: 'pending',
      template: 'pending',
    },
    
    // Training status
    trainingStatus: {
      status: 'not_started',
      message: '',
      progress: 0,
      completed: false,
    },
    
    // Loading states
    isUploading: false,
    isProcessing: false,
    
    // Error handling
    errors: [],
    
    // Validation
    validationErrors: {},
  }),

  getters: {
    allDocumentsUploaded: (state) => {
      return state.trainingDocuments.sample && 
             state.trainingDocuments.reference && 
             state.trainingDocuments.template
    },
    
    uploadComplete: (state) => {
      return state.uploadStatus.sample === 'completed' &&
             state.uploadStatus.reference === 'completed' &&
             state.uploadStatus.template === 'completed'
    },
    
    totalUploadProgress: (state) => {
      const total = state.uploadProgress.sample + 
                   state.uploadProgress.reference + 
                   state.uploadProgress.template
      return Math.round(total / 3)
    },
    
    hasErrors: (state) => {
      return state.errors.length > 0 || Object.keys(state.validationErrors).length > 0
    },
    
    canStartTraining: (state) => {
      return state.allDocumentsUploaded && !state.isProcessing && !state.hasErrors
    },
  },

  actions: {
    // Clear all errors
    clearErrors() {
      this.errors = []
      this.validationErrors = {}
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
    
    // Validate file
    validateFile(file, documentType) {
      this.validationErrors[documentType] = []
      
      // Check file type
      if (!file.name.toLowerCase().endsWith('.pdf')) {
        this.validationErrors[documentType].push('File must be a PDF')
        return false
      }
      
      // Check file size (10MB limit)
      const maxSize = 10 * 1024 * 1024
      if (file.size > maxSize) {
        this.validationErrors[documentType].push('File size must be less than 10MB')
        return false
      }
      
      // Clear validation errors if valid
      delete this.validationErrors[documentType]
      return true
    },
    
    // Set upload progress
    setUploadProgress(documentType, progress) {
      this.uploadProgress[documentType] = progress
    },
    
    // Set upload status
    setUploadStatus(documentType, status) {
      this.uploadStatus[documentType] = status
    },
    
    // Upload single document
    async uploadDocument(file, documentType) {
      try {
        this.clearErrors()
        
        // Validate file
        if (!this.validateFile(file, documentType)) {
          throw new Error(`Invalid ${documentType} file`)
        }
        
        this.setUploadStatus(documentType, 'uploading')
        this.setUploadProgress(documentType, 0)
        this.isUploading = true
        
        // Simulate upload progress
        const progressInterval = setInterval(() => {
          if (this.uploadProgress[documentType] < 90) {
            this.setUploadProgress(documentType, this.uploadProgress[documentType] + 10)
          }
        }, 200)
        
        // Upload document
        const response = await trainingAPI.uploadDocument(file, documentType)
        
        clearInterval(progressInterval)
        this.setUploadProgress(documentType, 100)
        this.setUploadStatus(documentType, 'completed')
        
        // Store document info
        this.trainingDocuments[documentType] = {
          file,
          filename: file.name,
          size: file.size,
          documentId: response.document_id,
          uploadedAt: new Date().toISOString(),
        }
        
        this.isUploading = false
        
        // Check if all documents are now uploaded and trigger training
        if (this.allDocumentsUploaded) {
          await this.startTraining()
        }
        
        return response
        
      } catch (error) {
        this.setUploadStatus(documentType, 'error')
        this.setUploadProgress(documentType, 0)
        this.addError(`Failed to upload ${documentType} document: ${error.message}`)
        this.isUploading = false
        throw error
      }
    },
    
    // Start training process
    async startTraining() {
      try {
        this.isProcessing = true
        this.trainingStatus = {
          status: 'processing',
          message: 'Training AI model with uploaded documents...',
          progress: 25,
          completed: false,
        }
        
        // Process training documents
        const trainingStatus = await trainingAPI.processTraining()
        
        this.trainingStatus = trainingStatus
        this.isProcessing = false
        
        return trainingStatus
        
      } catch (error) {
        this.trainingStatus = {
          status: 'failed',
          message: 'Training failed. Please try again.',
          progress: 0,
          completed: false,
        }
        this.isProcessing = false
        this.addError(`Training failed: ${error.message}`)
        throw error
      }
    },
    
    // Upload all documents at once
    async uploadAllDocuments(sampleFile, referenceFile, templateFile) {
      try {
        this.clearErrors()
        
        // Validate all files
        const files = [
          { file: sampleFile, type: 'sample' },
          { file: referenceFile, type: 'reference' },
          { file: templateFile, type: 'template' },
        ]
        
        for (const { file, type } of files) {
          if (!this.validateFile(file, type)) {
            throw new Error(`Invalid ${type} file`)
          }
        }
        
        this.isUploading = true
        this.isProcessing = true
        
        // Set all to uploading
        for (const { type } of files) {
          this.setUploadStatus(type, 'uploading')
          this.setUploadProgress(type, 0)
        }
        
        // Simulate upload progress
        const progressInterval = setInterval(() => {
          for (const { type } of files) {
            if (this.uploadProgress[type] < 90) {
              this.setUploadProgress(type, this.uploadProgress[type] + 5)
            }
          }
        }, 300)
        
        // Upload all documents
        const response = await trainingAPI.uploadAllDocuments(
          sampleFile, 
          referenceFile, 
          templateFile
        )
        
        clearInterval(progressInterval)
        
        // Update progress and status
        for (const { file, type } of files) {
          this.setUploadProgress(type, 100)
          this.setUploadStatus(type, 'completed')
          
          this.trainingDocuments[type] = {
            file,
            filename: file.name,
            size: file.size,
            documentId: `${type}_${file.name}`,
            uploadedAt: new Date().toISOString(),
          }
        }
        
        // Update training status
        this.trainingStatus = {
          status: 'completed',
          message: 'Training completed successfully',
          progress: 100,
          completed: true,
        }
        
        this.isUploading = false
        this.isProcessing = false
        
        return response
        
      } catch (error) {
        // Reset all statuses on error
        for (const { type } of files) {
          this.setUploadStatus(type, 'error')
          this.setUploadProgress(type, 0)
        }
        
        this.addError(`Failed to upload documents: ${error.message}`)
        this.isUploading = false
        this.isProcessing = false
        throw error
      }
    },
    
    // Get training status
    async checkTrainingStatus() {
      try {
        const status = await trainingAPI.getTrainingStatus()
        this.trainingStatus = status
        return status
      } catch (error) {
        this.addError(`Failed to check training status: ${error.message}`)
        throw error
      }
    },
    
    // Initialize analyzer
    async initializeAnalyzer() {
      try {
        const response = await trainingAPI.initializeAnalyzer()
        return response
      } catch (error) {
        this.addError(`Failed to initialize analyzer: ${error.message}`)
        throw error
      }
    },
    
    // Reset store
    reset() {
      this.trainingDocuments = {
        sample: null,
        reference: null,
        template: null,
      }
      
      this.uploadProgress = {
        sample: 0,
        reference: 0,
        template: 0,
      }
      
      this.uploadStatus = {
        sample: 'pending',
        reference: 'pending',
        template: 'pending',
      }
      
      this.trainingStatus = {
        status: 'not_started',
        message: '',
        progress: 0,
        completed: false,
      }
      
      this.isUploading = false
      this.isProcessing = false
      this.errors = []
      this.validationErrors = {}
    },
    
    // Reset training data and backend context (soft delete)
    async resetTrainingData() {
      try {
        this.clearErrors()
        
        // Call backend to reset training context
        const response = await trainingAPI.resetTraining()
        
        // Reset local store state
        this.reset()
        
        // Add success message
        console.log('Training data reset successfully:', response.message)
        
        return response
        
      } catch (error) {
        this.addError(`Failed to reset training data: ${error.message}`)
        throw error
      }
    },

    // Hard reset - completely clear all training data from database and Anthropic
    async hardResetTrainingData() {
      console.log('hardResetTrainingData method called')
      try {
        this.clearErrors()
        
        // Call backend to hard reset training context
        const response = await trainingAPI.hardResetTraining()
        
        // Reset local store state
        this.reset()
        
        // Add success message
        console.log('Training data hard reset successfully:', response.message)
        
        return response
        
      } catch (error) {
        this.addError(`Failed to hard reset training data: ${error.message}`)
        throw error
      }
    },
    
    // Remove document
    removeDocument(documentType) {
      this.trainingDocuments[documentType] = null
      this.uploadProgress[documentType] = 0
      this.uploadStatus[documentType] = 'pending'
      
      // Clear related validation errors
      if (this.validationErrors[documentType]) {
        delete this.validationErrors[documentType]
      }
    },

    // Debug method to check available methods
    debugMethods() {
      console.log('Available store methods:', Object.getOwnPropertyNames(this))
      console.log('hardResetTrainingData available:', typeof this.hardResetTrainingData)
      return {
        methods: Object.getOwnPropertyNames(this),
        hasHardReset: typeof this.hardResetTrainingData === 'function'
      }
    },

    // Test method to verify store is working
    testMethod() {
      console.log('Test method called - store is working')
      return 'Store is working correctly'
    },
  },
}) 