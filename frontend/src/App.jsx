import React, { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, useNavigate } from 'react-router-dom'
import * as apiClient from './api/client'
import useAppStore from './store/appStore'
import { MainLayout } from './components/Layout/Navbar'
import { TimeRangePicker } from './components/Forms/TimeRangePicker'
import { Dashboard } from './pages/Dashboard'
import { Explorer } from './pages/Explorer'
import { Settings } from './pages/Settings'
import './styles/globals.css'

function AppRoot() {
  const [connections, setConnections] = useState([])
  const [loading, setLoading] = useState(true)
  const selectedConnectionId = useAppStore((s) => s.selectedConnectionId)
  const setSelectedConnectionId = useAppStore((s) => s.setSelectedConnectionId)

  useEffect(() => {
    const fetchConnections = async () => {
      try {
        const res = await apiClient.getConnections()
        setConnections(res.data || [])
        if (res.data?.length > 0 && !selectedConnectionId) {
          setSelectedConnectionId(res.data[0].id)
        }
      } catch (error) {
        console.error('Failed to fetch connections:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchConnections()
  }, [selectedConnectionId, setSelectedConnectionId])

  const refetchConnections = async () => {
    try {
      const res = await apiClient.getConnections()
      setConnections(res.data || [])
      if (res.data?.length > 0) {
        setSelectedConnectionId(res.data[0].id)
      }
    } catch (error) {
      console.error('Failed to refetch connections:', error)
    }
  }

  if (loading) {
    return <div className="loading">Loading...</div>
  }

  return (
    <Router>
      <MainLayout>
        <div className="app-controls">
          <div className="connection-selector">
            <label>Connection:</label>
            {connections.length > 0 ? (
              <select
                value={selectedConnectionId || ''}
                onChange={(e) => setSelectedConnectionId(parseInt(e.target.value))}
              >
                <option value="">Select a connection...</option>
                {connections.map((conn) => (
                  <option key={conn.id} value={conn.id}>
                    {conn.name} ({conn.db_type})
                  </option>
                ))}
              </select>
            ) : (
              <p>No connections. Go to Settings to add one.</p>
            )}
          </div>
          <TimeRangePicker />
        </div>

        <Routes>
          <Route path="/" element={<Dashboard connId={selectedConnectionId} />} />
          <Route path="/explorer" element={<Explorer connId={selectedConnectionId} />} />
          <Route path="/settings" element={<Settings onConnectionsUpdated={refetchConnections} />} />
        </Routes>
      </MainLayout>
    </Router>
  )
}

export default AppRoot
