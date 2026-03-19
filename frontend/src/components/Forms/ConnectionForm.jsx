import React, { useState } from 'react'
import * as apiClient from '../../api/client'

export const ConnectionForm = ({ onSuccess }) => {
  const [formData, setFormData] = useState({
    name: '',
    db_type: 'postgres',
    host: '',
    port: 5432,
    database: '',
    username: '',
    password: '',
  })
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData((prev) => ({
      ...prev,
      [name]: name === 'port' ? parseInt(value) : value,
    }))
  }

  const handleTest = async () => {
    setLoading(true)
    try {
      const res = await apiClient.testConnection(formData)
      setMessage(res.data.message)
    } catch (error) {
      setMessage(error.response?.data?.detail || 'Connection failed')
    } finally {
      setLoading(false)
    }
  }

  const handleCreate = async () => {
    setLoading(true)
    try {
      await apiClient.createConnection(formData)
      setMessage('Connection created successfully!')
      setFormData({
        name: '',
        db_type: 'postgres',
        host: '',
        port: 5432,
        database: '',
        username: '',
        password: '',
      })
      onSuccess?.()
    } catch (error) {
      setMessage(error.response?.data?.detail || 'Failed to create connection')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="connection-form">
      <h3>Add Database Connection</h3>
      
      <div className="form-group">
        <label>Connection Name</label>
        <input
          type="text"
          name="name"
          value={formData.name}
          onChange={handleChange}
          placeholder="e.g., prod-postgres"
        />
      </div>

      <div className="form-group">
        <label>Database Type</label>
        <select
          name="db_type"
          value={formData.db_type}
          onChange={handleChange}
        >
          <option value="postgres">PostgreSQL</option>
          <option value="db2">IBM DB2</option>
        </select>
      </div>

      <div className="form-row">
        <div className="form-group">
          <label>Host</label>
          <input
            type="text"
            name="host"
            value={formData.host}
            onChange={handleChange}
            placeholder="localhost"
          />
        </div>
        <div className="form-group">
          <label>Port</label>
          <input
            type="number"
            name="port"
            value={formData.port}
            onChange={handleChange}
          />
        </div>
      </div>

      <div className="form-group">
        <label>Database</label>
        <input
          type="text"
          name="database"
          value={formData.database}
          onChange={handleChange}
          placeholder="dbname"
        />
      </div>

      <div className="form-group">
        <label>Username</label>
        <input
          type="text"
          name="username"
          value={formData.username}
          onChange={handleChange}
          placeholder="user"
        />
      </div>

      <div className="form-group">
        <label>Password</label>
        <input
          type="password"
          name="password"
          value={formData.password}
          onChange={handleChange}
          placeholder="password"
        />
      </div>

      {message && <div className="message">{message}</div>}

      <div className="form-actions">
        <button onClick={handleTest} disabled={loading} className="btn-secondary">
          {loading ? 'Testing...' : 'Test Connection'}
        </button>
        <button onClick={handleCreate} disabled={loading} className="btn-primary">
          {loading ? 'Creating...' : 'Create Connection'}
        </button>
      </div>
    </div>
  )
}

export const LogUploadForm = ({ connId, dbType, onSuccess }) => {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')

  const handleFileChange = (e) => {
    setFile(e.target.files[0])
  }

  const handleUpload = async () => {
    if (!file) {
      setMessage('Please select a file')
      return
    }

    setLoading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('conn_id', connId)
      formData.append('db_type', dbType)

      const res = await apiClient.ingestLogs(formData)
      setMessage(res.data.message)
      setFile(null)
      onSuccess?.()
    } catch (error) {
      setMessage(error.response?.data?.detail || 'Upload failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="log-upload-form">
      <h3>Upload Log File</h3>
      
      <div className="form-group">
        <label>CSV File</label>
        <input
          type="file"
          accept=".csv"
          onChange={handleFileChange}
        />
        <small>Expected columns: ts, conn_id, db_type, database, schema, table, username, operation, duration_ms, rows, query_text, source</small>
      </div>

      {message && <div className="message">{message}</div>}

      <button onClick={handleUpload} disabled={loading || !file} className="btn-primary">
        {loading ? 'Uploading...' : 'Upload'}
      </button>
    </div>
  )
}
