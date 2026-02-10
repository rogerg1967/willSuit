<template>
  <div class="test-session-manager bg-white rounded-lg shadow-sm border border-gray-200">
    <!-- Header with Statistics -->
    <div class="p-6 border-b border-gray-200">
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-xl font-semibold text-gray-900">Test Session Management</h2>
        <button
          @click="refreshData"
          :disabled="loading"
          class="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50"
        >
          <svg class="h-4 w-4 mr-2" :class="{ 'animate-spin': loading }" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
          Refresh
        </button>
      </div>

      <!-- Statistics Cards -->
      <div v-if="statistics" class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div class="bg-blue-50 rounded-lg p-4">
          <div class="text-sm font-medium text-blue-900">Total Sessions</div>
          <div class="text-2xl font-bold text-blue-600">{{ statistics.total_sessions }}</div>
        </div>
        <div class="bg-green-50 rounded-lg p-4">
          <div class="text-sm font-medium text-green-900">Approved</div>
          <div class="text-2xl font-bold text-green-600">{{ statistics.validation_status.approved }}</div>
          <div class="text-xs text-green-700">{{ statistics.approval_rate }}% approval rate</div>
        </div>
        <div class="bg-yellow-50 rounded-lg p-4">
          <div class="text-sm font-medium text-yellow-900">Pending Review</div>
          <div class="text-2xl font-bold text-yellow-600">{{ statistics.validation_status.pending_review }}</div>
        </div>
        <!--
        <div class="bg-purple-50 rounded-lg p-4">
          <div class="text-sm font-medium text-purple-900">Avg Accuracy</div>
          <div class="text-2xl font-bold text-purple-600">
            {{ statistics.performance_metrics.average_accuracy ? Math.round(statistics.performance_metrics.average_accuracy * 100) + '%' : 'N/A' }}
          </div>
        </div>
      -->
      </div>

      <!-- Filters -->
      <div class="flex flex-wrap items-center gap-4">
        <div class="flex items-center space-x-2">
          <label class="text-sm font-medium text-gray-700">Status:</label>
          <select
            v-model="filters.statusFilter"
            @change="applyFilters"
            class="rounded-md border-gray-300 text-sm focus:border-blue-500 focus:ring-blue-500"
          >
            <option value="">All</option>
            <option value="processing">Processing</option>
            <option value="completed">Completed</option>
            <option value="failed">Failed</option>
          </select>
        </div>
        <div class="flex items-center space-x-2">
          <label class="text-sm font-medium text-gray-700">Validation:</label>
          <select
            v-model="filters.validationStatusFilter"
            @change="applyFilters"
            class="rounded-md border-gray-300 text-sm focus:border-blue-500 focus:ring-blue-500"
          >
            <option value="">All</option>
            <option value="pending">Pending</option>
            <option value="approved">Approved</option>
            <option value="needs_improvement">Needs Improvement</option>
          </select>
        </div>
        <div class="flex items-center space-x-2">
          <label class="text-sm font-medium text-gray-700">Show:</label>
          <select
            v-model="pagination.limit"
            @change="applyFilters"
            class="rounded-md border-gray-300 text-sm focus:border-blue-500 focus:ring-blue-500"
          >
            <option :value="10">10</option>
            <option :value="25">25</option>
            <option :value="50">50</option>
            <option :value="100">100</option>
          </select>
        </div>
      </div>
    </div>

    <!-- Sessions List -->
    <div class="p-6">
      <div v-if="loading && sessions.length === 0" class="flex items-center justify-center py-12">
        <div class="flex items-center space-x-3">
          <svg class="animate-spin h-6 w-6 text-blue-500" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
          </svg>
          <span class="text-gray-600">Loading sessions...</span>
        </div>
      </div>

      <div v-else-if="sessions.length === 0" class="text-center py-12">
        <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        <h3 class="mt-2 text-sm font-medium text-gray-900">No test sessions found</h3>
        <p class="mt-1 text-sm text-gray-500">Get started by uploading a test document for validation.</p>
      </div>

      <div v-else class="space-y-4">
        <div
          v-for="session in sessions"
          :key="session.session_id"
          class="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 transition-colors"
        >
          <div class="flex items-center justify-between">
            <div class="flex-1">
              <div class="flex items-center space-x-3 mb-2">
                <h4 class="text-lg font-medium text-gray-900">{{ session.session_name || session.test_document_filename }}</h4>
                <span :class="getStatusBadgeClass(session.status)" class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium">
                  {{ formatStatus(session.status) }}
                </span>
                <span :class="getValidationBadgeClass(session.validation_status)" class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium">
                  {{ formatValidationStatus(session.validation_status) }}
                </span>
              </div>
              
              <div class="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm text-gray-600">
                <div>
                  <span class="font-medium">Document:</span>
                  <div class="truncate">{{ session.test_document_filename }}</div>
                </div>
                <div>
                  <span class="font-medium">Questions:</span>
                  <div>{{ session.total_questions || 'N/A' }}</div>
                </div>
                <div>
                  <span class="font-medium">Accuracy:</span>
                  <div>{{ session.overall_accuracy ? Math.round(session.overall_accuracy * 100) + '%' : 'N/A' }}</div>
                </div>
                <div>
                  <span class="font-medium">Created:</span>
                  <div>{{ formatDate(session.created_at) }}</div>
                </div>
              </div>
            </div>

            <div class="flex items-center space-x-2 ml-4">
              <button
                @click="viewSessionDetails(session.session_id)"
                class="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                <svg class="h-4 w-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                </svg>
                View
              </button>
              
              <button
                @click="deleteSession(session.session_id)"
                :disabled="session.validation_approved"
                class="inline-flex items-center px-3 py-2 border border-red-300 shadow-sm text-sm leading-4 font-medium rounded-md text-red-700 bg-white hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 disabled:opacity-50 disabled:cursor-not-allowed"
                :title="session.validation_approved ? 'Cannot delete approved sessions' : 'Delete session'"
              >
                <svg class="h-4 w-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
                Delete
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Pagination -->
      <div v-if="sessions.length > 0" class="flex items-center justify-between mt-6 pt-4 border-t border-gray-200">
        <div class="text-sm text-gray-700">
          Showing {{ pagination.offset + 1 }} to {{ Math.min(pagination.offset + pagination.limit, sessionData.total_sessions) }} of {{ sessionData.total_sessions }} sessions
        </div>
        <div class="flex items-center space-x-2">
          <button
            @click="previousPage"
            :disabled="pagination.offset === 0"
            class="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Previous
          </button>
          <button
            @click="nextPage"
            :disabled="pagination.offset + pagination.limit >= sessionData.total_sessions"
            class="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { validationAPI } from '@/services/api'

export default {
  name: 'TestSessionManager',
  emits: ['view-session'],
  data() {
    return {
      loading: false,
      statistics: null,
      sessions: [],
      sessionData: { total_sessions: 0 },
      filters: {
        statusFilter: '',
        validationStatusFilter: ''
      },
      pagination: {
        limit: 25,
        offset: 0
      }
    }
  },
  async mounted() {
    await this.loadData()
  },
  methods: {
    async loadData() {
      this.loading = true
      try {
        await Promise.all([
          this.loadStatistics(),
          this.loadSessions()
        ])
      } catch (error) {
        console.error('Error loading session data:', error)
      } finally {
        this.loading = false
      }
    },

    async loadStatistics() {
      try {
        this.statistics = await validationAPI.getTestStatistics()
      } catch (error) {
        console.error('Error loading statistics:', error)
      }
    },

    async loadSessions() {
      try {
        const params = {
          limit: this.pagination.limit,
          offset: this.pagination.offset
        }
        
        if (this.filters.statusFilter) {
          params.statusFilter = this.filters.statusFilter
        }
        if (this.filters.validationStatusFilter) {
          params.validationStatusFilter = this.filters.validationStatusFilter
        }

        this.sessionData = await validationAPI.getTestSessions(params)
        this.sessions = this.sessionData.sessions || []
      } catch (error) {
        console.error('Error loading sessions:', error)
        this.sessions = []
      }
    },

    async refreshData() {
      await this.loadData()
    },

    async applyFilters() {
      this.pagination.offset = 0 // Reset to first page
      await this.loadSessions()
    },

    async previousPage() {
      if (this.pagination.offset > 0) {
        this.pagination.offset = Math.max(0, this.pagination.offset - this.pagination.limit)
        await this.loadSessions()
      }
    },

    async nextPage() {
      if (this.pagination.offset + this.pagination.limit < this.sessionData.total_sessions) {
        this.pagination.offset += this.pagination.limit
        await this.loadSessions()
      }
    },

    viewSessionDetails(sessionId) {
      this.$emit('view-session', sessionId)
    },

    async deleteSession(sessionId) {
      if (confirm('Are you sure you want to delete this test session? This action cannot be undone.')) {
        try {
          await validationAPI.deleteTestSession(sessionId)
          await this.loadData() // Refresh both sessions and statistics
        } catch (error) {
          console.error('Error deleting session:', error)
          alert('Failed to delete session. Please try again.')
        }
      }
    },

    getStatusBadgeClass(status) {
      const classes = {
        processing: 'bg-yellow-100 text-yellow-800',
        completed: 'bg-green-100 text-green-800',
        failed: 'bg-red-100 text-red-800'
      }
      return classes[status] || 'bg-gray-100 text-gray-800'
    },

    getValidationBadgeClass(validationStatus) {
      const classes = {
        pending: 'bg-blue-100 text-blue-800',
        approved: 'bg-green-100 text-green-800',
        needs_improvement: 'bg-orange-100 text-orange-800'
      }
      return classes[validationStatus] || 'bg-gray-100 text-gray-800'
    },

    formatStatus(status) {
      return status.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
    },

    formatValidationStatus(status) {
      return status.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
    },

    formatDate(dateString) {
      if (!dateString) return 'N/A'
      return new Date(dateString).toLocaleDateString()
    }
  }
}
</script>

<style scoped>
/* Component-specific styles if needed */
</style> 