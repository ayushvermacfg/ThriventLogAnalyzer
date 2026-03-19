import React, { useState } from 'react'
import dayjs from 'dayjs'
import useAppStore from '../../store/appStore'

export const TimeRangePicker = () => {
  const startTs = useAppStore((s) => s.startTs)
  const endTs = useAppStore((s) => s.endTs)
  const setTimeRange = useAppStore((s) => s.setTimeRange)
  const setPresetRange = useAppStore((s) => s.setPresetRange)
  const [customOpen, setCustomOpen] = useState(false)

  const presets = [
    { label: '24h', value: '24h' },
    { label: '7d', value: '7d' },
    { label: '30d', value: '30d' },
    { label: '90d', value: '90d' },
  ]

  return (
    <div className="time-range-picker">
      <div className="preset-buttons">
        {presets.map((preset) => (
          <button
            key={preset.value}
            onClick={() => setPresetRange(preset.value)}
            className="preset-btn"
          >
            {preset.label}
          </button>
        ))}
        <button
          onClick={() => setCustomOpen(!customOpen)}
          className="preset-btn"
        >
          Custom
        </button>
      </div>

      {customOpen && (
        <div className="custom-range">
          <div className="date-input-group">
            <label>Start</label>
            <input
              type="datetime-local"
              value={dayjs(startTs).format('YYYY-MM-DDTHH:mm')}
              onChange={(e) => {
                const newStart = dayjs(e.target.value).toISOString()
                setTimeRange(newStart, endTs)
              }}
            />
          </div>
          <div className="date-input-group">
            <label>End</label>
            <input
              type="datetime-local"
              value={dayjs(endTs).format('YYYY-MM-DDTHH:mm')}
              onChange={(e) => {
                const newEnd = dayjs(e.target.value).toISOString()
                setTimeRange(startTs, newEnd)
              }}
            />
          </div>
        </div>
      )}

      <div className="range-display">
        {dayjs(startTs).format('MMM DD, HH:mm')} - {dayjs(endTs).format('MMM DD, HH:mm')}
      </div>
    </div>
  )
}

export const FilterBar = ({ onFilter }) => {
  const [schema, setSchema] = useState('')
  const [table, setTable] = useState('')
  const [username, setUsername] = useState('')

  const handleFilter = () => {
    onFilter({ schema, table, username })
  }

  return (
    <div className="filter-bar">
      <input
        type="text"
        placeholder="Schema..."
        value={schema}
        onChange={(e) => setSchema(e.target.value)}
        className="filter-input"
      />
      <input
        type="text"
        placeholder="Table..."
        value={table}
        onChange={(e) => setTable(e.target.value)}
        className="filter-input"
      />
      <input
        type="text"
        placeholder="Username..."
        value={username}
        onChange={(e) => setUsername(e.target.value)}
        className="filter-input"
      />
      <button onClick={handleFilter} className="filter-btn">
        Filter
      </button>
    </div>
  )
}
