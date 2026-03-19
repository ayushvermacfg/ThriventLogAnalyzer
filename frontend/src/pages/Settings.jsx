import React, { useState, useEffect } from 'react'
import * as apiClient from '../api/client'
import { ConnectionForm, LogUploadForm } from '../components/Forms/ConnectionForm'

export const Settings = ({ onConnectionsUpdated }) => {
  const [connections, setConnections] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedConn, setSelectedConn] = useState(null)

  useEffect(() => {
    fetchConnections()
  }, [])

  const fetchConnections = async () => {
    try {
      const res = await apiClient.getConnections()
      setConnections(res.data || [])
    } catch (error) {
      console.error('Failed to fetch connections:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleConnectionCreated = () => {
    fetchConnections()
    onConnectionsUpdated?.()
  }

  const handleDeleteConnection = async (id) => {
    if (window.confirm('Are you sure?')) {
      try {
        await apiClient.deleteConnection(id)
        fetchConnections()
        onConnectionsUpdated?.()
      } catch (error) {
        console.error('Failed to delete connection:', error)
      }
    }
  }

  const handleSimulateData = async (connId) => {
    try {
      const res = await apiClient.simulateLogs(connId, 5000)
      alert(res.data.message)
    } catch (error) {
      alert('Failed to simulate data: ' + (error.response?.data?.detail || error.message))
    }
  }

  return (
    <div className="page-content settings-page">
      <h1>Settings</h1>

      <div className="settings-grid">
        <div className="settings-section">
          <ConnectionForm onSuccess={handleConnectionCreated} />
        </div>

        <div className="settings-section">
          <h3>Connections</h3>
          {loading ? (
            <p>Loading...</p>
          ) : connections.length > 0 ? (
            <table className="data-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Type</th>
                  <th>Host</th>
                  <th>Database</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {connections.map((conn) => (
                  <tr key={conn.id}>
                    <td>{conn.name}</td>
                    <td>{conn.db_type}</td>
                    <td>{conn.host}:{conn.port}</td>
                    <td>{conn.database}</td>
                    <td>
                      <button
                        onClick={() => handleSimulateData(conn.id)}
                        className="btn-small"
                      >
                        Simulate Data
                      </button>
                      <button
                        onClick={() => handleDeleteConnection(conn.id)}
                        className="btn-small btn-danger"
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p>No connections yet</p>
          )}
        </div>

        {selectedConn && (
          <div className="settings-section">
            <LogUploadForm
              connId={selectedConn.id}
              dbType={selectedConn.db_type}
              onSuccess={handleConnectionCreated}
            />
          </div>
        )}
      </div>
    </div>
  )
}
