import { create } from 'zustand'
import { subscribeWithSelector } from 'zustand/middleware'
import dayjs from 'dayjs'

const useAppStore = create(
  subscribeWithSelector((set) => ({
    // Connection
    selectedConnectionId: null,
    connections: [],
    setSelectedConnectionId: (id) => set({ selectedConnectionId: id }),
    setConnections: (connections) => set({ connections }),

    // Time range
    startTs: dayjs().subtract(7, 'd').toISOString(),
    endTs: dayjs().toISOString(),
    setTimeRange: (start, end) => set({ startTs: start, endTs: end }),
    setPresetRange: (preset) => {
      const end = dayjs().toISOString()
      let start
      if (preset === '24h') start = dayjs().subtract(1, 'd').toISOString()
      else if (preset === '7d') start = dayjs().subtract(7, 'd').toISOString()
      else if (preset === '30d') start = dayjs().subtract(30, 'd').toISOString()
      else if (preset === '90d') start = dayjs().subtract(90, 'd').toISOString()
      else start = dayjs().subtract(7, 'd').toISOString()
      set({ startTs: start, endTs: end })
    },

    // Filters
    filters: {},
    setFilters: (filters) => set({ filters }),

    // Theme
    theme: localStorage.getItem('theme') || 'light',
    setTheme: (theme) => {
      localStorage.setItem('theme', theme)
      set({ theme })
    },

    // Saved views
    savedViews: JSON.parse(localStorage.getItem('savedViews') || '[]'),
    addSavedView: (view) => set((state) => {
      const updated = [...state.savedViews, view]
      localStorage.setItem('savedViews', JSON.stringify(updated))
      return { savedViews: updated }
    }),
    removeSavedView: (index) => set((state) => {
      const updated = state.savedViews.filter((_, i) => i !== index)
      localStorage.setItem('savedViews', JSON.stringify(updated))
      return { savedViews: updated }
    }),

    // Loading and errors
    isLoading: false,
    error: null,
    setLoading: (loading) => set({ isLoading: loading }),
    setError: (error) => set({ error }),
  }))
)

export default useAppStore
