import axios from 'axios'

// Axios connection instance
export const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor hook for debugging logs
api.interceptors.request.use(
  (config) => {
    console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor hook
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error(`[API Error]`, error.response?.data || error.message)
    return Promise.reject(error)
  }
)
