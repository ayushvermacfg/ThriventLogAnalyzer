import React, { useState } from 'react'
import { MetricsCards, TopTables, UnusedTables } from '../components/Analytics/Metrics'
import { LogIngestion } from '../components/Logs/LogIngestion'

export const Dashboard = ({ connId }) => {
  const [refreshKey, setRefreshKey] = useState(0)

  const handleIngestionComplete = () => {
    // Refresh all metrics by changing the key
    setRefreshKey(prev => prev + 1)
  }

  return (
    <div className="page-content">
      <h1>Dashboard</h1>
      
      {connId ? (
        <>
          <MetricsCards key={`metrics-${refreshKey}`} connId={connId} />
          <div className="dashboard-grid">
            <div className="dashboard-section">
              <TopTables key={`top-${refreshKey}`} connId={connId} />
            </div>
            <div className="dashboard-section">
              <UnusedTables key={`unused-${refreshKey}`} connId={connId} />
            </div>
          </div>
          
          <div className="dashboard-section full-width">
            <LogIngestion connId={connId} onIngestionComplete={handleIngestionComplete} />
          </div>
        </>
      ) : (
        <p>Please select a connection</p>
      )}
    </div>
  )
}
