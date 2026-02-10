import { createRouter, createWebHistory } from 'vue-router'
import TrainingView from '../views/TrainingView.vue'
import ValidationView from '../views/ValidationView.vue'
import AnalysisView from '../views/AnalysisView.vue'
import ChatView from '../views/ChatView.vue'

const routes = [
  {
    path: '/',
    redirect: '/training'
  },
  {
    path: '/training',
    name: 'Training',
    component: TrainingView,
    meta: {
      title: 'AI Training Setup',
      description: 'Configure your AI document analyzer with training documents'
    }
  },
  {
    path: '/validation',
    name: 'Validation',
    component: ValidationView,
    meta: {
      title: 'Test Validation',
      description: 'Test and validate your AI training with sample documents'
    }
  },
  {
    path: '/analysis',
    name: 'Analysis',
    component: AnalysisView,
    meta: {
      title: 'Document Analysis',
      description: 'Analyze documents with AI-powered question answering'
    }
  },
  {
    path: '/chat',
    name: 'Chat',
    component: ChatView,
    meta: {
      title: 'Chat Context Messages',
      description: 'View all messages sent to Anthropic AI for document analysis'
    }
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/training'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    }
    return { top: 0 }
  }
})

// Navigation guards
router.beforeEach((to, from, next) => {
  // Update document title
  if (to.meta?.title) {
    document.title = `${to.meta.title} - AI Document Analyzer`
  } else {
    document.title = 'AI Document Analyzer'
  }
  
  next()
})

export default router 