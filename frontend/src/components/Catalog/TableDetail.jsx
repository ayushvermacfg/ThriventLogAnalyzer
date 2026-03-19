import React, { useState, useEffect } from 'react'
import * as apiClient from '../../api/client'

export const TableDetailHeader = ({ connId, schema, table }) => {
  const [rowEstimate, setRowEstimate] = useState(null)
  const [indexes, setIndexes] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchDetails = async () => {
      try {
        if (!connId || !schema || !table) return
        
        const [estRes, idxRes] = await Promise.all([
          apiClient.getRowEstimate(connId, schema, table),
          apiClient.getIndexes(connId, schema, table)
        ])
        
        setRowEstimate(estRes.data.row_estimate)
        setIndexes(idxRes.data.indexes || [])
      } catch (error) {
        console.error('Failed to fetch table details:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchDetails()
  }, [connId, schema, table])

  if (loading) return <div>Loading...</div>

  return (
    <div className="table-detail-header">
      <h2>{schema}.{table}</h2>
      <div className="header-info">
        <div className="info-item">
          <label>Row Estimate:</label>
          <span>{rowEstimate !== null ? rowEstimate.toLocaleString() : '—'}</span>
        </div>
        <div className="info-item">
          <label>Indexes:</label>
          <span>{indexes.length}</span>
        </div>
      </div>
      {indexes.length > 0 && (
        <div className="indexes-list">
          <h4>Indexes</h4>
          <ul>
            {indexes.map((idx, i) => (
              <li key={i}>{idx.name || JSON.stringify(idx)}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
