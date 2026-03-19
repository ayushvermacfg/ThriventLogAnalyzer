import React, { useState, useEffect } from 'react'
import * as apiClient from '../../api/client'

export const LogTable = ({ connId, schema, table, username }) => {
  const [logs, setLogs] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [limit, setLimit] = useState(50)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        if (!connId) return
        const res = await apiClient.getLogs({
          conn_id: connId,
          schema,
          table,
          username,
          page,
          limit
        })
        setLogs(res.data.logs || [])
        setTotal(res.data.total || 0)
      } catch (error) {
        console.error('Failed to fetch logs:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchLogs()
  }, [connId, schema, table, username, page, limit])

  if (loading) return <div>Loading...</div>

  const totalPages = Math.ceil(total / limit)

  return (
    <div className="log-table">
      <h3>Logs</h3>
      {logs.length > 0 ? (
        <>
          <table className="data-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Schema</th>
                <th>Table</th>
                <th>User</th>
                <th>Operation</th>
                <th>Duration (ms)</th>
                <th>Rows</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={log.id}>
                  <td>{new Date(log.ts).toLocaleString()}</td>
                  <td>{log.schema}</td>
                  <td>{log.table}</td>
                  <td>{log.username}</td>
                  <td>{log.operation}</td>
                  <td>{log.duration_ms.toFixed(2)}</td>
                  <td>{log.rows}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <div className="pagination">
            <button onClick={() => setPage(Math.max(1, page - 1))} disabled={page === 1}>
              Previous
            </button>
            <span>Page {page} of {totalPages}</span>
            <button onClick={() => setPage(Math.min(totalPages, page + 1))} disabled={page === totalPages}>
              Next
            </button>
          </div>
        </>
      ) : (
        <p>No logs available</p>
      )}
    </div>
  )
}
