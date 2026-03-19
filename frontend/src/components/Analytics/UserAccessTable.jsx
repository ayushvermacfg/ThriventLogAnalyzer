import React from 'react'

export const UserAccessTable = ({ username, tables }) => {
  return (
    <div className="user-access-table">
      <h3>Tables Accessed by {username}</h3>
      {tables && tables.length > 0 ? (
        <table className="data-table">
          <thead>
            <tr>
              <th>Schema</th>
              <th>Table</th>
              <th>Accesses</th>
              <th>Last Access</th>
            </tr>
          </thead>
          <tbody>
            {tables.map((t, i) => (
              <tr key={i}>
                <td>{t.schema}</td>
                <td>{t.table}</td>
                <td>{t.accesses}</td>
                <td>{t.last_access_ts ? new Date(t.last_access_ts).toLocaleString() : '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <p>No access data</p>
      )}
    </div>
  )
}
