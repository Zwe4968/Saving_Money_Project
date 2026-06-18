import { reactive, readonly } from 'vue'

export const API_BASE_URL = 'http://localhost:8000'

const state = reactive({
  user: null,
  isAuthenticated: !!localStorage.getItem('access_token'),
  token: localStorage.getItem('access_token') || null
})

// Retrieve cached user if present
const storedUser = localStorage.getItem('user')
if (storedUser) {
  try {
    state.user = JSON.parse(storedUser)
  } catch (e) {
    localStorage.removeItem('user')
  }
}

const methods = {
  login(token, user) {
    state.token = token
    state.user = user
    state.isAuthenticated = true
    localStorage.setItem('access_token', token)
    localStorage.setItem('user', JSON.stringify(user))
  },
  
  updateUser(user) {
    state.user = user
    localStorage.setItem('user', JSON.stringify(user))
  },

  logout() {
    state.token = null
    state.user = null
    state.isAuthenticated = false
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
  },
  
  async apiRequest(endpoint, options = {}) {
    const isFormData = options.body instanceof FormData
    const headers = {
      ...(isFormData ? {} : { 'Content-Type': 'application/json' }),
      ...options.headers
    }

    if (state.token) {
      headers['Authorization'] = `Bearer ${state.token}`
    }
    
    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers
      })
      
      if (response.status === 401) {
        this.logout()
        window.location.href = '/login'
        throw new Error('Session expired, please login again.')
      }
      
      const data = await response.json()
      
      if (!response.ok) {
        throw new Error(data.detail || 'An API error occurred')
      }
      
      return data
    } catch (err) {
      console.error(`API Error on ${endpoint}:`, err)
      throw err;
    }
  }
}

export default {
  state: readonly(state),
  ...methods
}
