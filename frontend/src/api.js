import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token if exists
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

// Response interceptor
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

// Dashboard
export const getDashboard = () => api.get('/dashboard/')
export const getHealth = () => api.get('/health/')
export const getBotStatus = () => api.get('/bot/status/')
export const controlBot = (action) => api.post('/bot/control/', { action })
export const getSettings = () => api.get('/settings/')
export const updateSettings = (data) => api.put('/settings/', data)

// Posts
export const getPosts = (params) => api.get('/content/posts/', { params })
export const getPost = (id) => api.get(`/content/posts/${id}/`)
export const createPost = (data) => api.post('/content/posts/create/', data)
export const updatePost = (id, data) => api.put(`/content/posts/${id}/`, data)
export const deletePost = (id) => api.delete(`/content/posts/${id}/`)
export const generatePost = (data) => api.post('/content/generate/', data)
export const generateFromNews = (data) => api.post('/content/generate/from-news/', data)
export const publishPost = (data) => api.post('/content/publish/', data)
export const getCategories = () => api.get('/content/categories/')
export const getContentStats = () => api.get('/content/stats/')

// News
export const getNews = (params) => api.get('/news/', { params })
export const getNewsSources = () => api.get('/news/sources/')
export const createNewsSource = (data) => api.post('/news/sources/create/', data)
export const fetchNews = (data) => api.post('/news/fetch/', data)
export const getFreshNews = (params) => api.get('/news/fresh/', { params })

// Comments
export const getComments = (params) => api.get('/comments/', { params })
export const getComment = (id) => api.get(`/comments/${id}/`)
export const replyToComment = (id) => api.post(`/comments/${id}/reply/`)
export const getPendingComments = () => api.get('/comments/pending/')
export const replyToAllPending = () => api.post('/comments/pending/')
export const getCommentStats = () => api.get('/comments/stats/')

// Analytics
export const getPostAnalytics = () => api.get('/analytics/posts/')
export const getChannelAnalytics = () => api.get('/analytics/channel/')
export const getAnalyticsDashboard = () => api.get('/analytics/dashboard/')
export const generateReport = (data) => api.post('/analytics/reports/generate/', data)
export const getReports = () => api.get('/analytics/reports/')

// Scheduler
export const getScheduleConfig = () => api.get('/scheduler/config/')
export const updateScheduleConfig = (data) => api.put('/scheduler/config/', data)
export const getSchedules = (params) => api.get('/scheduler/', { params })
export const pauseScheduler = (data) => api.post('/scheduler/pause/', data)
export const resumeScheduler = () => api.post('/scheduler/resume/')
export const getScheduleStatus = () => api.get('/scheduler/status/')

// AI
export const getAIProviders = () => api.get('/ai/providers/')
export const updateAIProvider = (id, data) => api.put(`/ai/providers/${id}/`, data)
export const getAIHealth = () => api.get('/ai/health/')
export const getAIUsage = () => api.get('/ai/usage/')
export const getAIStats = () => api.get('/ai/stats/')

// Images
export const getImageProviders = () => api.get('/images/providers/')
export const generateImage = (data) => api.post('/images/generate/', data)
export const getImageHistory = () => api.get('/images/history/')

// Auth
export const login = (data) => api.post('/users/login/', data)
export const register = (data) => api.post('/users/register/', data)
export const getProfile = () => api.get('/users/profile/')

export default api
