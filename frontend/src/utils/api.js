import axios from 'axios'

// API Configuration - Connect directly to FastAPI backend
const FINSPHERE_API = 'http://localhost:8001'

// Create axios instance
const apiClient = axios.create({
  baseURL: FINSPHERE_API,
  headers: {
    'Content-Type': 'application/json',
  },
})

// FinSphere API calls (your actual backend)
export const finsphereAPI = {
  // Upload CSV
  uploadCSV: (formData) =>
    apiClient.post('/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),

  // Run analysis (all 5 agents)
  analyzeFinances: () => apiClient.post('/analyze'),

  // Get individual results
  getInsights: () => apiClient.get('/insights'),
  getCreditScore: () => apiClient.get('/credit-score'),
  getInvestmentRecommendations: () => apiClient.get('/investment-recommendations'),
  getDashboard: () => apiClient.get('/dashboard'),

  // Reset data
  resetData: () => apiClient.delete('/reset'),

  // Combined upload + analyze (convenience method)
  uploadAndAnalyze: async (formData) => {
    const uploadResponse = await apiClient.post('/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })

    const analyzeResponse = await apiClient.post('/analyze')

    return {
      data: {
        upload: uploadResponse.data,
        analysis: analyzeResponse.data,
      },
    }
  },

  // Simulator
  simulate: (data) => apiClient.post('/simulate', data),

  // Goal planner endpoints
  getGoalStatus: () => apiClient.get('/goal-status'),
  setGoal: (goalData) => apiClient.post('/set-goal', goalData),
}
