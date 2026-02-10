<template>
  <div class="max-w-7xl mx-auto p-6">
    <div class="mb-8">
      <h1 class="text-3xl font-bold text-gray-900 mb-2">Chat Context Messages</h1>
      <p class="text-gray-600">View all messages sent to Anthropic AI for document analysis</p>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6" v-if="stats">
      <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center">
              <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"></path>
              </svg>
            </div>
          </div>
          <div class="ml-5 w-0 flex-1">
            <dl>
              <dt class="text-sm font-medium text-gray-500 truncate">Active Contexts</dt>
              <dd class="text-lg font-medium text-gray-900">{{ stats.active_contexts }}</dd>
            </dl>
          </div>
        </div>
      </div>

      <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center">
              <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z"></path>
              </svg>
            </div>
          </div>
          <div class="ml-5 w-0 flex-1">
            <dl>
              <dt class="text-sm font-medium text-gray-500 truncate">Total Messages</dt>
              <dd class="text-lg font-medium text-gray-900">{{ stats.total_messages }}</dd>
            </dl>
          </div>
        </div>
      </div>

      <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-purple-500 rounded-full flex items-center justify-center">
              <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path>
              </svg>
            </div>
          </div>
          <div class="ml-5 w-0 flex-1">
            <dl>
              <dt class="text-sm font-medium text-gray-500 truncate">Context Types</dt>
              <dd class="text-lg font-medium text-gray-900">{{ Object.keys(stats.context_types || {}).length }}</dd>
            </dl>
          </div>
        </div>
      </div>

      <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
        <div class="flex items-center">
          <div class="flex-shrink-0">
            <div class="w-8 h-8 bg-orange-500 rounded-full flex items-center justify-center">
              <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
            </div>
          </div>
          <div class="ml-5 w-0 flex-1">
            <dl>
              <dt class="text-sm font-medium text-gray-500 truncate">Updated</dt>
              <dd class="text-sm font-medium text-gray-900">{{ formatTime(stats.timestamp) }}</dd>
            </dl>
          </div>
        </div>
      </div>
    </div>

    <!-- Filters -->
    <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-6">
      <div class="flex flex-wrap gap-4 items-center">
        <div class="flex-1 min-w-0">
          <label class="block text-sm font-medium text-gray-700 mb-1">Context Type</label>
          <select v-model="selectedContextType" @change="loadChatContexts" class="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500">
            <option value="">All Types</option>
            <option v-for="(count, type) in stats?.context_types || {}" :key="type" :value="type">
              {{ type }} ({{ count }})
            </option>
          </select>
        </div>
        <div class="flex-1 min-w-0">
          <label class="block text-sm font-medium text-gray-700 mb-1">Session ID</label>
          <input 
            v-model="sessionIdFilter" 
            @keyup.enter="filterBySession"
            type="text" 
            placeholder="Enter session ID..."
            class="block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
          />
        </div>
        <div class="flex gap-2 mt-6">
          <button @click="filterBySession" class="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500">
            Filter by Session
          </button>
          <button @click="clearFilters" class="bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500">
            Clear Filters
          </button>
        </div>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="flex justify-center items-center py-8">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
    </div>

    <!-- Error State -->
    <div v-if="error" class="bg-red-50 border border-red-200 rounded-md p-4 mb-6">
      <div class="flex">
        <div class="flex-shrink-0">
          <svg class="h-5 w-5 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
          </svg>
        </div>
        <div class="ml-3">
          <h3 class="text-sm font-medium text-red-800">Error</h3>
          <p class="text-sm text-red-700 mt-1">{{ error }}</p>
        </div>
      </div>
    </div>

    <!-- Chat Contexts List -->
    <div v-if="!loading && !error" class="space-y-4">
      <div v-for="context in chatContexts" :key="context.id" class="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
        <div class="p-4 border-b border-gray-200">
          <div class="flex items-center justify-between">
            <div class="flex items-center space-x-3">
              <div class="flex-shrink-0">
                <div class="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                  <svg class="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"></path>
                  </svg>
                </div>
              </div>
              <div>
                <h3 class="text-lg font-medium text-gray-900">{{ context.session_id }}</h3>
                <p class="text-sm text-gray-500">{{ context.context_type }} • {{ context.message_count }} messages</p>
              </div>
            </div>
            <div class="flex items-center space-x-2">
              <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                {{ context.context_type }}
              </span>
              <button 
                @click="toggleMessages(context.id)"
                class="text-blue-600 hover:text-blue-800 font-medium text-sm"
              >
                {{ expandedContexts.has(context.id) ? 'Hide Messages' : 'Show Messages' }}
              </button>
            </div>
          </div>
          <div class="mt-2 text-sm text-gray-500">
            Created: {{ formatTime(context.created_at) }}
          </div>
        </div>

        <!-- Messages for this context -->
        <div v-if="expandedContexts.has(context.id)" class="p-4 bg-gray-50">
          <div v-if="loadingMessages.has(context.id)" class="flex justify-center py-4">
            <div class="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
          </div>
          
          <div v-else-if="contextMessages[context.id]" class="space-y-3">
            <div v-for="message in contextMessages[context.id]" :key="message.id" class="border rounded-lg p-3 bg-white">
              <div class="flex items-center justify-between mb-2">
                <div class="flex items-center space-x-2">
                  <span class="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium"
                        :class="getRoleClass(message.role)">
                    {{ message.role }}
                  </span>
                  <span class="text-xs text-gray-500">{{ message.message_type }}</span>
                  <span v-if="message.model_used" class="text-xs text-gray-500">• {{ message.model_used }}</span>
                </div>
                <div class="text-xs text-gray-500">
                  {{ formatTime(message.created_at) }}
                </div>
              </div>
              
              <div class="mb-2">
                <div v-if="message.content_type === 'structured' && message.parsed_content" class="bg-gray-100 rounded p-2">
                  <pre class="text-xs text-gray-700 whitespace-pre-wrap">{{ formatStructuredContent(message.parsed_content) }}</pre>
                </div>
                <div v-else class="prose prose-sm max-w-none">
                  <p class="text-gray-700 whitespace-pre-wrap">{{ message.content }}</p>
                </div>
              </div>

              <!-- Token usage info -->
              <div v-if="message.token_usage" class="mt-2 text-xs text-gray-500">
                <span class="inline-flex items-center space-x-1">
                  <span>Tokens:</span>
                  <span v-if="message.token_usage.input_tokens">In: {{ message.token_usage.input_tokens }}</span>
                  <span v-if="message.token_usage.output_tokens">Out: {{ message.token_usage.output_tokens }}</span>
                  <span v-if="message.token_usage.cache_read_input_tokens">Cache: {{ message.token_usage.cache_read_input_tokens }}</span>
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-if="chatContexts.length === 0" class="text-center py-12">
        <div class="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg class="w-6 h-6 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"></path>
          </svg>
        </div>
        <h3 class="text-lg font-medium text-gray-900 mb-2">No chat contexts found</h3>
        <p class="text-gray-500">Try analyzing some documents to see chat contexts appear here.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { chatAPI } from '@/services/api.js'

// Reactive state
const loading = ref(true)
const error = ref('')
const chatContexts = ref([])
const stats = ref(null)
const selectedContextType = ref('')
const sessionIdFilter = ref('')
const expandedContexts = ref(new Set())
const contextMessages = ref({})
const loadingMessages = ref(new Set())

// Load chat contexts
const loadChatContexts = async () => {
  try {
    loading.value = true
    error.value = ''
    
    const params = {}
    if (selectedContextType.value) {
      params.context_type = selectedContextType.value
    }
    
    const data = await chatAPI.getChatContexts(params)
    chatContexts.value = data
    
  } catch (err) {
    error.value = err.response?.data?.detail || err.message || 'Failed to load chat contexts'
  } finally {
    loading.value = false
  }
}

// Load chat statistics
const loadStats = async () => {
  try {
    const data = await chatAPI.getChatStats()
    stats.value = data
  } catch (err) {
    console.error('Failed to load stats:', err)
  }
}

// Filter by session ID
const filterBySession = async () => {
  if (!sessionIdFilter.value.trim()) {
    await loadChatContexts()
    return
  }
  
  try {
    loading.value = true
    error.value = ''
    
    const data = await chatAPI.getChatContextBySession(sessionIdFilter.value.trim())
    chatContexts.value = [data.context]
    
  } catch (err) {
    error.value = err.response?.data?.detail || err.message || 'Failed to find session'
  } finally {
    loading.value = false
  }
}

// Clear filters
const clearFilters = async () => {
  selectedContextType.value = ''
  sessionIdFilter.value = ''
  await loadChatContexts()
}

// Toggle messages visibility
const toggleMessages = async (contextId) => {
  if (expandedContexts.value.has(contextId)) {
    expandedContexts.value.delete(contextId)
  } else {
    expandedContexts.value.add(contextId)
    
    // Load messages if not already loaded
    if (!contextMessages.value[contextId]) {
      await loadMessages(contextId)
    }
  }
}

// Load messages for a context
const loadMessages = async (contextId) => {
  try {
    loadingMessages.value.add(contextId)
    
    const messages = await chatAPI.getChatMessages(contextId)
    contextMessages.value[contextId] = messages
    
  } catch (err) {
    console.error(`Failed to load messages for context ${contextId}:`, err)
    error.value = `Failed to load messages: ${err.response?.data?.detail || err.message}`
  } finally {
    loadingMessages.value.delete(contextId)
  }
}

// Format timestamp
const formatTime = (timestamp) => {
  const date = new Date(timestamp)
  return date.toLocaleString()
}

// Get role CSS class
const getRoleClass = (role) => {
  switch (role) {
    case 'user':
      return 'bg-blue-100 text-blue-800'
    case 'assistant':
      return 'bg-green-100 text-green-800'
    case 'system':
      return 'bg-gray-100 text-gray-800'
    default:
      return 'bg-gray-100 text-gray-800'
  }
}

// Format structured content
const formatStructuredContent = (content) => {
  if (Array.isArray(content)) {
    return content.map(item => {
      if (typeof item === 'object') {
        return JSON.stringify(item, null, 2)
      }
      return item
    }).join('\n---\n')
  }
  return JSON.stringify(content, null, 2)
}

// Load data on mount
onMounted(async () => {
  await Promise.all([loadStats(), loadChatContexts()])
})
</script> 