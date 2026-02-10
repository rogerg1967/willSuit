<template>
  <div class="flex items-center justify-center" :class="containerClass">
    <div class="relative">
      <!-- Spinning circle -->
      <div 
        :class="spinnerClass" 
        class="animate-spin rounded-full border-solid border-t-transparent"
      ></div>
      
      <!-- Optional icon in center -->
      <div v-if="showIcon" class="absolute inset-0 flex items-center justify-center">
        <svg 
          :class="iconClass" 
          fill="currentColor" 
          viewBox="0 0 20 20"
        >
          <path fill-rule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z" clip-rule="evenodd" />
        </svg>
      </div>
    </div>
    
    <!-- Loading text -->
    <div v-if="text" :class="textClass" class="font-medium">
      {{ text }}
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  size: {
    type: String,
    default: 'md',
    validator: (value) => ['xs', 'sm', 'md', 'lg', 'xl'].includes(value)
  },
  color: {
    type: String,
    default: 'blue',
    validator: (value) => ['blue', 'green', 'red', 'yellow', 'purple', 'gray'].includes(value)
  },
  text: {
    type: String,
    default: ''
  },
  showIcon: {
    type: Boolean,
    default: false
  },
  inline: {
    type: Boolean,
    default: false
  }
})

const sizeClasses = {
  xs: {
    spinner: 'w-4 h-4 border-2',
    icon: 'w-2 h-2',
    text: 'text-xs ml-2'
  },
  sm: {
    spinner: 'w-6 h-6 border-2',
    icon: 'w-3 h-3',
    text: 'text-sm ml-2'
  },
  md: {
    spinner: 'w-8 h-8 border-2',
    icon: 'w-4 h-4',
    text: 'text-base ml-3'
  },
  lg: {
    spinner: 'w-12 h-12 border-3',
    icon: 'w-6 h-6',
    text: 'text-lg ml-4'
  },
  xl: {
    spinner: 'w-16 h-16 border-4',
    icon: 'w-8 h-8',
    text: 'text-xl ml-4'
  }
}

const colorClasses = {
  blue: 'border-blue-600 text-blue-600',
  green: 'border-green-600 text-green-600',
  red: 'border-red-600 text-red-600',
  yellow: 'border-yellow-600 text-yellow-600',
  purple: 'border-purple-600 text-purple-600',
  gray: 'border-gray-600 text-gray-600'
}

const containerClass = computed(() => {
  return props.inline ? 'inline-flex' : 'flex'
})

const spinnerClass = computed(() => {
  const size = sizeClasses[props.size]
  const color = colorClasses[props.color]
  return `${size.spinner} ${color}`
})

const iconClass = computed(() => {
  const size = sizeClasses[props.size]
  const color = colorClasses[props.color]
  return `${size.icon} ${color}`
})

const textClass = computed(() => {
  const size = sizeClasses[props.size]
  const color = colorClasses[props.color]
  return `${size.text} ${color}`
})
</script>

<style scoped>
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.animate-spin {
  animation: spin 1s linear infinite;
}
</style> 