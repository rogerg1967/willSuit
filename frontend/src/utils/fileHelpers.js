// File validation utilities
export const validateFile = (file, maxSizeMB = 10) => {
  const errors = []
  
  // Check if file exists
  if (!file) {
    errors.push('No file selected')
    return { isValid: false, errors }
  }
  
  // Check file type
  if (!file.name.toLowerCase().endsWith('.pdf')) {
    errors.push('File must be a PDF document')
  }
  
  if (file.type && file.type !== 'application/pdf') {
    errors.push('File type must be PDF')
  }
  
  // Check file size
  const maxSizeBytes = maxSizeMB * 1024 * 1024
  if (file.size > maxSizeBytes) {
    errors.push(`File size must be less than ${maxSizeMB}MB`)
  }
  
  // Check minimum file size (100KB)
  if (file.size < 100 * 1024) {
    errors.push('File appears to be too small for a valid PDF')
  }
  
  return {
    isValid: errors.length === 0,
    errors
  }
}

// Format file size for display
export const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes'
  
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

// Get file extension
export const getFileExtension = (filename) => {
  return filename.slice((filename.lastIndexOf(".") - 1 >>> 0) + 2)
}

// Generate unique file ID
export const generateFileId = (filename) => {
  const timestamp = Date.now()
  const random = Math.random().toString(36).substring(2, 15)
  const extension = getFileExtension(filename)
  return `${timestamp}_${random}.${extension}`
}

// Check if file is PDF
export const isPDF = (file) => {
  return file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf')
}

// Read file as data URL
export const readFileAsDataURL = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = (e) => resolve(e.target.result)
    reader.onerror = (e) => reject(e)
    reader.readAsDataURL(file)
  })
}

// Read file as text
export const readFileAsText = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = (e) => resolve(e.target.result)
    reader.onerror = (e) => reject(e)
    reader.readAsText(file)
  })
}

// Create file from blob
export const createFileFromBlob = (blob, filename) => {
  return new File([blob], filename, { type: blob.type })
}

// Download file from blob
export const downloadFile = (blob, filename) => {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

// Export data as JSON file
export const exportJSON = (data, filename = 'export.json') => {
  const jsonString = JSON.stringify(data, null, 2)
  const blob = new Blob([jsonString], { type: 'application/json' })
  downloadFile(blob, filename)
}

// Export data as CSV file
export const exportCSV = (data, filename = 'export.csv') => {
  if (!Array.isArray(data) || data.length === 0) {
    throw new Error('Data must be a non-empty array')
  }
  
  const headers = Object.keys(data[0])
  const csvContent = [
    headers.join(','),
    ...data.map(row => 
      headers.map(header => {
        const value = row[header]
        // Escape commas and quotes in CSV
        return typeof value === 'string' && (value.includes(',') || value.includes('"'))
          ? `"${value.replace(/"/g, '""')}"`
          : value
      }).join(',')
    )
  ].join('\n')
  
  const blob = new Blob([csvContent], { type: 'text/csv' })
  downloadFile(blob, filename)
}

// Format date for display
export const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString()
}

// Format date for filename
export const formatDateForFilename = (date = new Date()) => {
  return date.toISOString().replace(/[:.]/g, '-').slice(0, 19)
}

// Debounce function for file operations
export const debounce = (func, wait) => {
  let timeout
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout)
      func(...args)
    }
    clearTimeout(timeout)
    timeout = setTimeout(later, wait)
  }
}

// Throttle function for upload progress
export const throttle = (func, limit) => {
  let inThrottle
  return function(...args) {
    if (!inThrottle) {
      func.apply(this, args)
      inThrottle = true
      setTimeout(() => inThrottle = false, limit)
    }
  }
}

// Create progress tracker for file operations
export const createProgressTracker = (onProgress) => {
  return {
    update: throttle((progress) => {
      if (typeof onProgress === 'function') {
        onProgress(Math.round(progress))
      }
    }, 100)
  }
}

export default {
  validateFile,
  formatFileSize,
  getFileExtension,
  generateFileId,
  isPDF,
  readFileAsDataURL,
  readFileAsText,
  createFileFromBlob,
  downloadFile,
  exportJSON,
  exportCSV,
  formatDate,
  formatDateForFilename,
  debounce,
  throttle,
  createProgressTracker,
} 