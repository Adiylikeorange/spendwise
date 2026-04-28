const BASE = 'http://127.0.0.1:5001/api'

function getToken() {
  return localStorage.getItem('spendwise_token')
}

function authHeaders() {
  const token = getToken()
  return token ? { Authorization: `Bearer ${token}` } : {}
}

async function apiFetch(path, options = {}) {
  const { method = 'GET', body, params } = options

  let url = `${BASE}${path}`
  if (params) {
    const qs = new URLSearchParams(params).toString()
    url += `?${qs}`
  }

  const config = {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...authHeaders(),
    },
  }

  if (body) {
    config.body = JSON.stringify(body)
  }

  const res = await fetch(url, config)
  const data = await res.json()

  if (!res.ok) {
    throw new Error(data.error || 'Something went wrong')
  }

  return data
}

// Auth
export const authAPI = {
  signup: (data) => apiFetch('/auth/signup', { method: 'POST', body: data }),
  login: (data) => apiFetch('/auth/login', { method: 'POST', body: data }),
  getMe: () => apiFetch('/auth/me'),
  updateProfile: (data) => apiFetch('/auth/profile', { method: 'PUT', body: data }),
}

// Expenses
export const expensesAPI = {
  add: (description, date) => apiFetch('/expenses', { method: 'POST', body: { description, date } }),
  list: (params) => apiFetch('/expenses', { params }),
  update: (id, data) => apiFetch(`/expenses/${id}`, { method: 'PUT', body: data }),
  delete: (id) => apiFetch(`/expenses/${id}`, { method: 'DELETE' }),
}

// Analytics
export const analyticsAPI = {
  summary: () => apiFetch('/analytics/summary'),
  comparison: () => apiFetch('/analytics/comparison'),
  heatmap: () => apiFetch('/analytics/heatmap'),
  alerts: () => apiFetch('/analytics/alerts'),
}

// Chat
export const chatAPI = {
  send: (message) => apiFetch('/chat', { method: 'POST', body: { message } }),
  history: () => apiFetch('/chat/history'),
  clear: () => apiFetch('/chat/history', { method: 'DELETE' }),
}

// Predictions
export const predictAPI = {
  predict: (months) => apiFetch('/predict', { method: 'POST', body: { months } }),
  habits: () => apiFetch('/predict/habits'),
}
