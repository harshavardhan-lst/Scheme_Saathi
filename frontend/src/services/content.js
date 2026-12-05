import api from './api'

export const searchContent = (params) => api.get('/content/search', { params })
export const getRecentNotices = (limit = 5) => api.get('/content/notices', { params: { limit } })
export const getAdminAccess = () => api.get('/admin/access')
export const uploadContentSource = (formData) =>
  api.post('/admin/sources', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
export const explainContentSource = (id, language, mode) =>
  api.post(`/content/${id}/explain`, { language, mode })
