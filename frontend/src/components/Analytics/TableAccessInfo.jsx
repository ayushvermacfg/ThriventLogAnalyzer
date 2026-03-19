import React, { useState, useEffect } from 'react'
import * as apiClient from '../../api/client'

export const TableAccessInfo = ({ connId, schema, table }) => {
  const [accessSummary, setAccessSummary] = useState(null)
  const [tableUsers, setTableUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (connId && schema && table) {
      fetchAccessInfo()
    }
  }, [connId, schema, table])

  const fetchAccessInfo = async () => {
    setLoading(true)
    setError('')
    try {
      const [summaryRes, usersRes] = await Promise.all([
        apiClient.getTableAccessSummary(connId, schema, table),
        apiClient.getTableUsers(connId, schema, table)
      ])
      
      setAccessSummary(summaryRes.data)
      setTableUsers(usersRes.data.users || [])
    } catch (err) {
      console.error('Failed to fetch access info:', err)
      setError('Failed to load table access information')
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <div className="table-access-loading">Loading access info...</div>
  if (error) return <div className="table-access-error">{error}</div>

  return (
    <div className="table-access-info">
      <h3>📊 Table Access Information</h3>
      
      {accessSummary && (
        <div className="access-summary">
          <div className="summary-cards">
            <div className="info-card">
              <div className="info-label">Total Accesses</div>
              <div className="info-value">{accessSummary.total_accesses}</div>
            </div>
            <div className="info-card">
              <div className="info-label">Unique Users</div>
              <div className="info-value" style={{color: '#2563eb'}}>{accessSummary.unique_users}</div>
            </div>
            <div className="info-card">
              <div className="info-label">Most Active User</div>
              <div className="info-value" style={{fontSize: '0.9rem'}}>
                {accessSummary.most_active_user || 'N/A'}
              </div>
            </div>
            <div className="info-card">
              <div className="info-label">Most Active Count</div>
              <div className="info-value">{accessSummary.most_active_count}</div>
            </div>
          </div>

          {accessSummary.operations && accessSummary.operations.length > 0 && (
            <div className="operations-breakdown">
              <h4>Operation Breakdown</h4>
              <div className="operations-list">
                {accessSummary.operations.map((op) => (
                  <div key={op.operation} className="operation-item">
                    <span className="operation-name">{op.operation}</span>
                    <span className="operation-count">{op.count}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {tableUsers && tableUsers.length > 0 && (
        <div className="users-table-section">
          <h4>👥 Users Who Accessed This Table</h4>
          <table className="data-table">
            <thead>
              <tr>
                <th>User</th>
                <th>Accesses</th>
                <th>First Access</th>
                <th>Last Access</th>
                <th>Operations</th>
              </tr>
            </thead>
            <tbody>
              {tableUsers.map((user) => (
                <tr key={user.username}>
                  <td>{user.username}</td>
                  <td>{user.access_count}</td>
                  <td>{user.first_access ? new Date(user.first_access).toLocaleDateString() : 'N/A'}</td>
                  <td>{user.last_access ? new Date(user.last_access).toLocaleDateString() : 'N/A'}</td>
                  <td>{user.operations_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tableUsers.length === 0 && !loading && (
        <p style={{color: 'var(--text-secondary)', marginTop: '1rem'}}>
          No user access data available yet. Ingest logs to see access patterns.
        </p>
      )}
    </div>
  )
}
