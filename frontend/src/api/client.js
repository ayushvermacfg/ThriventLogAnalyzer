import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
})

// Request interceptor
client.interceptors.request.use(
  (config) => {
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor
client.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API error:', error)
    return Promise.reject(error)
  }
)

// Health check
export const checkHealth = () => client.get('/health')

// Connections
export const testConnection = (data) => client.post('/connections/test', data)
export const createConnection = (data) => client.post('/connections', data)
export const getConnections = () => client.get('/connections')
export const deleteConnection = (id) => client.delete(`/connections/${id}`)

// Catalog
export const getSchemas = (connId) => client.get(`/catalog/schemas?conn_id=${connId}`)
export const getTables = (connId, schema) => client.get(`/catalog/tables?conn_id=${connId}&schema=${schema}`)
export const getRowEstimate = (connId, schema, table) => 
  client.get(`/catalog/table/row-estimate?conn_id=${connId}&schema=${schema}&table=${table}`)
export const getIndexes = (connId, schema, table) => 
  client.get(`/catalog/indexes?conn_id=${connId}&schema=${schema}&table=${table}`)
export const getIndexHints = (connId, schema, table) => 
  client.get(`/catalog/hints/indexes?conn_id=${connId}&schema=${schema}&table=${table}`)

// Logs
export const getLogs = (params) => client.get('/logs', { params })
export const ingestLogs = (formData) => 
  client.post('/logs/ingest', formData, { headers: { 'Content-Type': 'multipart/form-data' } })
export const simulateLogs = (connId, numEvents) => 
  client.post(`/logs/simulate?conn_id=${connId}&num_events=${numEvents}`)
export const ingestRealData = (connId, schema, table) =>
  client.post(`/logs/ingest-real-data?conn_id=${connId}&schema=${schema}&table=${table}`)
export const ingestAllRealData = (connId) =>
  client.post(`/logs/ingest-all-real-data?conn_id=${connId}`)

// Analytics
export const getTopTables = (params) => client.get('/analytics/top-tables', { params })
export const getUnusedTables = (connId, since) => 
  client.get(`/analytics/unused-tables?conn_id=${connId}&since=${since}`)
export const getTableUsage = (params) => client.get('/analytics/table-usage', { params })
export const getUsersForTable = (params) => client.get('/analytics/users-for-table', { params })
export const getUserAccess = (params) => client.get('/analytics/user-access', { params })
export const getSchemaSummary = (params) => client.get('/analytics/schema-summary', { params })
export const getSlowQueries = (params) => client.get('/analytics/slow-queries', { params })
export const detectAnomalies = (params) => client.get('/analytics/anomalies', { params })
export const exportAnalytics = (params) => client.get('/analytics/export', { params, responseType: 'blob' })
export const getTableUsers = (connId, schema, table) =>
  client.get(`/analytics/table-users?conn_id=${connId}&schema=${schema}&table=${table}`)
export const getTableAccessSummary = (connId, schema, table) =>
  client.get(`/analytics/table-access-summary?conn_id=${connId}&schema=${schema}&table=${table}`)
export const getSchemaAccessStats = (connId, schema) =>
  client.get(`/analytics/schema-access-stats?conn_id=${connId}&schema=${schema}`)

export default client
