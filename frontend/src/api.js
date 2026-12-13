import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ||
    'http://127.0.0.1:8000/api'
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

export function getError(error) {
  const detail = error.response?.data?.detail

  if (Array.isArray(detail)) {
    return detail.map(item => item.msg).join(', ')
  }

  return detail || 'Something went wrong. Please try again.'
}

export default api