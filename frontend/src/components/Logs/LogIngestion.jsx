import React, { useState, useEffect } from 'react'
import * as apiClient from '../../api/client'

export const LogIngestion = ({ connId, onIngestionComplete }) => {
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [simulateCount, setSimulateCount] = useState(1000)
  const [uploadFile, setUploadFile] = useState(null)
  const [dbType, setDbType] = useState('postgresql')
  const [schemas, setSchemas] = useState([])
  const [selectedSchema, setSelectedSchema] = useState('')
  const [tables, setTables] = useState([])
  const [selectedTable, setSelectedTable] = useState('')
  const [loadingTables, setLoadingTables] = useState(false)

  // Fetch schemas on component mount
  useEffect(() => {
    if (connId) {
      fetchSchemas()
    }
  }, [connId])

  // Fetch tables when schema changes
  useEffect(() => {
    if (connId && selectedSchema) {
      fetchTables(selectedSchema)
    }
  }, [selectedSchema])

  const fetchSchemas = async () => {
    try {
      const res = await apiClient.getSchemas(connId)
      const userSchemas = (res.data.schemas || []).filter(s => 
        !s.startsWith('pg_') && !['information_schema', 'template1', 'pg_toast'].includes(s)
      )
      setSchemas(userSchemas)
      if (userSchemas.length > 0) {
        setSelectedSchema(userSchemas[0])
      }
    } catch (err) {
      console.error('Failed to fetch schemas:', err)
    }
  }

  const fetchTables = async (schema) => {
    setLoadingTables(true)
    try {
      const res = await apiClient.getTables(connId, schema)
      setTables(res.data.tables || [])
      if (res.data.tables && res.data.tables.length > 0) {
        setSelectedTable(res.data.tables[0])
      }
    } catch (err) {
      console.error('Failed to fetch tables:', err)
      setTables([])
    } finally {
      setLoadingTables(false)
    }
  }

  const handleSimulate = async () => {
    setLoading(true)
    setError('')
    setMessage('')
    try {
      const res = await apiClient.simulateLogs(connId, simulateCount)
      setMessage(res.data.message)
      setSimulateCount(1000)
      if (onIngestionComplete) {
        setTimeout(onIngestionComplete, 1000)
      }
    } catch (err) {
      const errorMsg = err.response?.data?.detail || err.message || 'Failed to simulate logs'
      console.error('Simulation error:', err)
      setError(errorMsg)
    } finally {
      setLoading(false)
    }
  }

  const handleIngestRealData = async () => {
    if (!selectedSchema || !selectedTable) {
      setError('Please select a schema and table')
      return
    }

    setLoading(true)
    setError('')
    setMessage('')
    try {
      const res = await apiClient.ingestRealData(connId, selectedSchema, selectedTable)
      setMessage(res.data.message)
      if (onIngestionComplete) {
        setTimeout(onIngestionComplete, 1000)
      }
    } catch (err) {
      const errorMsg = err.response?.data?.detail || err.message || 'Failed to ingest real data'
      console.error('Ingestion error:', err)
      setError(errorMsg)
    } finally {
      setLoading(false)
    }
  }

  const handleIngestAllRealData = async () => {
    setLoading(true)
    setError('')
    setMessage('')
    try {
      const res = await apiClient.ingestAllRealData(connId)
      setMessage(res.data.message)
      if (onIngestionComplete) {
        setTimeout(onIngestionComplete, 1000)
      }
    } catch (err) {
      const errorMsg = err.response?.data?.detail || err.message || 'Failed to ingest real data'
      console.error('Ingestion error:', err)
      setError(errorMsg)
    } finally {
      setLoading(false)
    }
  }

  const handleUpload = async () => {
    if (!uploadFile) {
      setError('Please select a file')
      return
    }

    setLoading(true)
    setError('')
    setMessage('')
    try {
      const formData = new FormData()
      formData.append('conn_id', connId)
      formData.append('db_type', dbType)
      formData.append('file', uploadFile)

      const res = await apiClient.ingestLogs(formData)
      setMessage(res.data.message)
      setUploadFile(null)
      if (onIngestionComplete) {
        setTimeout(onIngestionComplete, 1000)
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload logs')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="log-ingestion-panel">
      <h2>📥 Ingest Logs</h2>
      
      {error && <div className="error-message">{error}</div>}
      {message && <div className="success-message">{message}</div>}

      <div className="ingestion-grid">
        {/* Real Data Section */}
        <div className="ingestion-card">
          <h3>📊 Ingest Real Data</h3>
          <p>Import actual data from your database tables as log events</p>
          
          <div className="form-group">
            <label htmlFor="schema-select">Schema</label>
            <select
              id="schema-select"
              value={selectedSchema}
              onChange={(e) => setSelectedSchema(e.target.value)}
              disabled={loading || schemas.length === 0}
              className="form-input"
            >
              {schemas.map(s => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="table-select">Table</label>
            <select
              id="table-select"
              value={selectedTable}
              onChange={(e) => setSelectedTable(e.target.value)}
              disabled={loading || loadingTables || tables.length === 0}
              className="form-input"
            >
              {tables.map(t => <option key={t} value={t}>{t}</option>)}
            </select>
            {loadingTables && <p style={{fontSize: '0.75rem', color: 'var(--text-secondary)'}}>Loading tables...</p>}
          </div>

          <div style={{display: 'flex', gap: '0.5rem', flexDirection: 'column'}}>
            <button
              onClick={handleIngestRealData}
              disabled={loading || !selectedSchema || !selectedTable}
              className="btn-primary"
            >
              {loading ? 'Ingesting...' : 'Ingest This Table'}
            </button>
            <button
              onClick={handleIngestAllRealData}
              disabled={loading}
              className="btn-secondary"
              style={{padding: '0.5rem 1rem', fontSize: '0.875rem'}}
            >
              {loading ? 'Ingesting...' : 'Ingest All Tables'}
            </button>
          </div>
        </div>

        {/* Simulate Logs Section */}
        <div className="ingestion-card">
          <h3>🤖 Simulate Sample Logs</h3>
          <p>Generate sample log events for testing and demonstration</p>
          
          <div className="form-group">
            <label htmlFor="simulate-count">Number of Events</label>
            <input
              id="simulate-count"
              type="number"
              min="1"
              max="100000"
              value={simulateCount}
              onChange={(e) => setSimulateCount(parseInt(e.target.value))}
              disabled={loading}
              className="form-input"
            />
          </div>
          
          <button
            onClick={handleSimulate}
            disabled={loading || !connId}
            className="btn-primary"
          >
            {loading ? 'Generating...' : 'Generate Logs'}
          </button>
        </div>

        {/* Upload CSV Section */}
        <div className="ingestion-card">
          <h3>📤 Upload CSV Logs</h3>
          <p>Upload a CSV file with log events from your database</p>
          
          <div className="form-group">
            <label htmlFor="db-type">Database Type</label>
            <select
              id="db-type"
              value={dbType}
              onChange={(e) => setDbType(e.target.value)}
              disabled={loading}
              className="form-input"
            >
              <option value="postgresql">PostgreSQL</option>
              <option value="db2">DB2</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="csv-file">CSV File</label>
            <input
              id="csv-file"
              type="file"
              accept=".csv"
              onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
              disabled={loading}
              className="form-input"
            />
            {uploadFile && <p className="file-name">Selected: {uploadFile.name}</p>}
          </div>
          
          <button
            onClick={handleUpload}
            disabled={loading || !connId || !uploadFile}
            className="btn-primary"
          >
            {loading ? 'Uploading...' : 'Upload Logs'}
          </button>
        </div>
      </div>
    </div>
  )
}
