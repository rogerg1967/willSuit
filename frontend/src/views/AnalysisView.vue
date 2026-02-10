<template>
  <div class="analysis-view min-h-screen bg-gray-50 py-8">
    <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
      <DocumentAnalyzer />
    </div>
  </div>
</template>

<script setup>
import DocumentAnalyzer from '../components/DocumentAnalyzer.vue'
</script>

<style scoped>
.analysis-view {
  @apply min-h-screen;
}
</style> 