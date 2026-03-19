import React, { useState, useEffect } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line } from 'recharts'
import * as apiClient from '../../api/client'
import useAppStore from '../../store/appStore'

export const MetricsCards = ({ connId }) => {
  const startTs = useAppStore((s) => s.startTs)
  const endTs = useAppStore((s) => s.endTs)
  const [metrics, setMetrics] = useState({ totalEvents: 0, uniqueUsers: 0, topTable: '-', p95: '-' })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchMetrics = async () => {
      try {
        if (!connId) return
        const res = await apiClient.getTopTables({ conn_id: connId, start_ts: startTs, end_ts: endTs, limit: 1 })
        const tables = res.data.tables || []
        
        setMetrics({
          totalEvents: tables.reduce((sum, t) => sum + (t.total_accesses || 0), 0),
          uniqueUsers: tables[0]?.unique_users || 0,
          topTable: tables[0]?.table || '-',
          p95: tables[0]?.p95_duration_ms ? tables[0].p95_duration_ms.toFixed(2) : '-'
        })
      } catch (error) {
        console.error('Failed to fetch metrics:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchMetrics()
  }, [connId, startTs, endTs])

  return (
    <div className="metrics-cards">
      <div className="metric-card">
        <div className="metric-label">Total Events</div>
        <div className="metric-value">{metrics.totalEvents}</div>
      </div>
      <div className="metric-card">
        <div className="metric-label">Unique Users</div>
        <div className="metric-value">{metrics.uniqueUsers}</div>
      </div>
      <div className="metric-card">
        <div className="metric-label">Top Table</div>
        <div className="metric-value">{metrics.topTable}</div>
      </div>
      <div className="metric-card">
        <div className="metric-label">p95 Duration (ms)</div>
        <div className="metric-value">{metrics.p95}</div>
      </div>
    </div>
  )
}

export const TopTables = ({ connId }) => {
  const startTs = useAppStore((s) => s.startTs)
  const endTs = useAppStore((s) => s.endTs)
  const [tables, setTables] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchTables = async () => {
      try {
        if (!connId) return
        const res = await apiClient.getTopTables({
          conn_id: connId,
          start_ts: startTs,
          end_ts: endTs,
          limit: 20
        })
        setTables(res.data.tables || [])
      } catch (error) {
        console.error('Failed to fetch top tables:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchTables()
  }, [connId, startTs, endTs])

  if (loading) return <div>Loading...</div>

  return (
    <div className="top-tables">
      <h3>Top Tables</h3>
      {tables.length > 0 ? (
        <>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={tables}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="table" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="total_accesses" fill="#8884d8" name="Accesses" />
            </BarChart>
          </ResponsiveContainer>
          <table className="data-table">
            <thead>
              <tr>
                <th>Schema</th>
                <th>Table</th>
                <th>Accesses</th>
                <th>Unique Users</th>
                <th>p95 Duration (ms)</th>
              </tr>
            </thead>
            <tbody>
              {tables.map((t, i) => (
                <tr key={i}>
                  <td>{t.schema}</td>
                  <td>{t.table}</td>
                  <td>{t.total_accesses}</td>
                  <td>{t.unique_users}</td>
                  <td>{t.p95_duration_ms ? t.p95_duration_ms.toFixed(2) : '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      ) : (
        <p>No data available</p>
      )}
    </div>
  )
}

export const UnusedTables = ({ connId }) => {
  const startTs = useAppStore((s) => s.startTs)
  const [tables, setTables] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchUnused = async () => {
      try {
        if (!connId) return
        const res = await apiClient.getUnusedTables(connId, startTs)
        setTables(res.data.unused_tables || [])
      } catch (error) {
        console.error('Failed to fetch unused tables:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchUnused()
  }, [connId, startTs])

  if (loading) return <div>Loading...</div>

  return (
    <div className="unused-tables">
      <h3>Unused Tables</h3>
      {tables.length > 0 ? (
        <table className="data-table">
          <thead>
            <tr>
              <th>Schema</th>
              <th>Table</th>
            </tr>
          </thead>
          <tbody>
            {tables.map((t, i) => (
              <tr key={i}>
                <td>{t.schema}</td>
                <td>{t.table}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <p>No unused tables</p>
      )}
    </div>
  )
}

export const TableUsageChart = ({ connId, schema, table }) => {
  const startTs = useAppStore((s) => s.startTs)
  const endTs = useAppStore((s) => s.endTs)
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchUsage = async () => {
      try {
        if (!connId || !schema || !table) return
        const res = await apiClient.getTableUsage({
          conn_id: connId,
          schema,
          table,
          start_ts: startTs,
          end_ts: endTs,
          bucket: 'hour'
        })
        setData(res.data.usage || [])
      } catch (error) {
        console.error('Failed to fetch table usage:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchUsage()
  }, [connId, schema, table, startTs, endTs])

  if (loading) return <div>Loading...</div>

  return (
    <div className="table-usage-chart">
      <h3>{schema}.{table} Usage</h3>
      {data.length > 0 ? (
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="ts" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="accesses" stroke="#8884d8" name="Accesses" />
          </LineChart>
        </ResponsiveContainer>
      ) : (
        <p>No data available</p>
      )}
    </div>
  )
}
