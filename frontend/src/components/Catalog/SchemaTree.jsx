import React, { useState, useEffect } from 'react'
import * as apiClient from '../../api/client'

export const SchemaTree = ({ connId, onSelectTable }) => {
  const [schemas, setSchemas] = useState([])
  const [expandedSchemas, setExpandedSchemas] = useState(new Set())
  const [tables, setTables] = useState({})
  const [rowEstimates, setRowEstimates] = useState({})
  const [loadingEstimates, setLoadingEstimates] = useState(new Set())
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchSchemas = async () => {
      try {
        if (!connId) return
        const res = await apiClient.getSchemas(connId)
        setSchemas(res.data.schemas || [])
      } catch (error) {
        console.error('Failed to fetch schemas:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchSchemas()
  }, [connId])

  const toggleSchema = async (schema) => {
    if (expandedSchemas.has(schema)) {
      setExpandedSchemas(new Set([...expandedSchemas].filter(s => s !== schema)))
    } else {
      setExpandedSchemas(new Set([...expandedSchemas, schema]))
      
      // Fetch tables for this schema if not already loaded
      if (!tables[schema]) {
        try {
          const res = await apiClient.getTables(connId, schema)
          const tableList = res.data.tables || []
          setTables(prev => ({ ...prev, [schema]: tableList }))
          
          // Fetch row estimates for each table
          tableList.forEach(table => {
            if (!rowEstimates[`${schema}.${table}`]) {
              fetchRowEstimate(connId, schema, table)
            }
          })
        } catch (error) {
          console.error('Failed to fetch tables:', error)
        }
      }
    }
  }

  const fetchRowEstimate = async (connId, schema, table) => {
    const key = `${schema}.${table}`
    setLoadingEstimates(prev => new Set([...prev, key]))
    try {
      const res = await apiClient.getRowEstimate(connId, schema, table)
      setRowEstimates(prev => ({ ...prev, [key]: res.data.row_estimate }))
    } catch (error) {
      console.error(`Failed to fetch row estimate for ${schema}.${table}:`, error)
      setRowEstimates(prev => ({ ...prev, [key]: 'N/A' }))
    } finally {
      setLoadingEstimates(prev => {
        const updated = new Set(prev)
        updated.delete(key)
        return updated
      })
    }
  }

  if (loading) return <div>Loading schemas...</div>

  return (
    <div className="schema-tree">
      <h3>Schemas</h3>
      <ul className="tree-list">
        {schemas.map((schema) => (
          <li key={schema} className="tree-item">
            <div
              className="tree-node"
              onClick={() => toggleSchema(schema)}
            >
              <span className="tree-toggle">
                {expandedSchemas.has(schema) ? '▼' : '▶'}
              </span>
              <span className="tree-label">{schema}</span>
            </div>
            
            {expandedSchemas.has(schema) && tables[schema] && (
              <ul className="tree-children">
                {tables[schema].map((table) => {
                  const rowEstKey = `${schema}.${table}`
                  const rowEst = rowEstimates[rowEstKey]
                  const isLoadingEst = loadingEstimates.has(rowEstKey)
                  
                  return (
                    <li
                      key={table}
                      className="tree-item table-item"
                      onClick={() => onSelectTable(schema, table)}
                    >
                      <span className="tree-label table-label">
                        📋 {table}
                        <span className="row-estimate">
                          {isLoadingEst ? '...' : rowEst !== undefined && rowEst !== null ? `(${rowEst.toLocaleString()} rows)` : ''}
                        </span>
                      </span>
                    </li>
                  )
                })}
              </ul>
            )}
          </li>
        ))}
      </ul>
    </div>
  )
}

export const TableList = ({ connId, schema }) => {
  const [tables, setTables] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchTables = async () => {
      try {
        if (!connId || !schema) return
        const res = await apiClient.getTables(connId, schema)
        setTables(res.data.tables || [])
      } catch (error) {
        console.error('Failed to fetch tables:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchTables()
  }, [connId, schema])

  if (loading) return <div>Loading...</div>

  return (
    <div className="table-list">
      <h3>Tables in {schema}</h3>
      {tables.length > 0 ? (
        <ul>
          {tables.map((table) => (
            <li key={table}>{table}</li>
          ))}
        </ul>
      ) : (
        <p>No tables found</p>
      )}
    </div>
  )
}
