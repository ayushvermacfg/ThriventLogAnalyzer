import React, { useState } from 'react'
import { SchemaTree, TableList } from '../components/Catalog/SchemaTree'
import { TableDetailHeader } from '../components/Catalog/TableDetail'
import { LogTable } from '../components/Logs/LogTable'
import { TableUsageChart } from '../components/Analytics/Metrics'
import { TableAccessInfo } from '../components/Analytics/TableAccessInfo'

export const Explorer = ({ connId }) => {
  const [selectedTable, setSelectedTable] = useState(null)
  const [selectedSchema, setSelectedSchema] = useState(null)

  const handleSelectTable = (schema, table) => {
    setSelectedSchema(schema)
    setSelectedTable(table)
  }

  return (
    <div className="page-content explorer-layout">
      <h1>Explorer</h1>
      
      {connId ? (
        <div className="explorer-container">
          <div className="explorer-left">
            <SchemaTree connId={connId} onSelectTable={handleSelectTable} />
          </div>
          
          <div className="explorer-right">
            {selectedSchema && selectedTable ? (
              <>
                <TableDetailHeader connId={connId} schema={selectedSchema} table={selectedTable} />
                <TableAccessInfo connId={connId} schema={selectedSchema} table={selectedTable} />
                <TableUsageChart connId={connId} schema={selectedSchema} table={selectedTable} />
                <LogTable connId={connId} schema={selectedSchema} table={selectedTable} />
              </>
            ) : (
              <p>Select a table from the schema tree</p>
            )}
          </div>
        </div>
      ) : (
        <p>Please select a connection</p>
      )}
    </div>
  )
}
