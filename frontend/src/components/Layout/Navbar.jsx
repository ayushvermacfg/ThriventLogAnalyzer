import React from 'react'
import { NavLink } from 'react-router-dom'
import clsx from 'clsx'
import useAppStore from '../../store/appStore'
import '../../styles/globals.css'

export const ThemeToggle = () => {
  const theme = useAppStore((s) => s.theme)
  const setTheme = useAppStore((s) => s.setTheme)

  const toggleTheme = () => {
    const newTheme = theme === 'light' ? 'dark' : 'light'
    setTheme(newTheme)
    document.documentElement.setAttribute('data-theme', newTheme)
  }

  return (
    <button onClick={toggleTheme} className="theme-toggle">
      {theme === 'light' ? '🌙' : '☀️'}
    </button>
  )
}

export const Navbar = () => {
  return (
    <nav className="navbar">
      <div className="nav-content">
        <h1 className="nav-title">📊 Log Analyzer</h1>
        <div className="nav-links">
          <NavLink to="/" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
            Dashboard
          </NavLink>
          <NavLink to="/explorer" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
            Explorer
          </NavLink>
          <NavLink to="/settings" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
            Settings
          </NavLink>
        </div>
        <ThemeToggle />
      </div>
    </nav>
  )
}

export const Sidebar = ({ children }) => {
  return (
    <aside className="sidebar">
      {children}
    </aside>
  )
}

export const MainLayout = ({ children }) => {
  const theme = useAppStore((s) => s.theme)

  React.useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
  }, [theme])

  return (
    <div className="layout">
      <Navbar />
      <main className="main-container">
        {children}
      </main>
    </div>
  )
}
