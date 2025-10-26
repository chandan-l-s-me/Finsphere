import React from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import './Navbar.css'

function Navbar() {
  const location = useLocation()
  const navigate = useNavigate()

  const handleLogout = () => {
    // Clear session and redirect to home
    localStorage.clear()
    navigate('/')
  }

  return (
    <nav className="navbar">
      {/* Logo */}
      <div className="logo" onClick={() => navigate('/')}>
        💠 FinSphere
      </div>

      {/* Links */}
      <div className="nav-links">
        <Link
          to="/upload"
          className={location.pathname === '/upload' ? 'active' : ''}
        >
          Upload
        </Link>

        <Link
          to="/dashboard"
          className={location.pathname === '/dashboard' ? 'active' : ''}
        >
          Dashboard
        </Link>

        <Link
          to="/performance"
          className={location.pathname === '/performance' ? 'active' : ''}
        >
          Performance
        </Link>

        <Link
          to="/report"
          className={location.pathname === '/report' ? 'active' : ''}
        >
          Report
        </Link>

        
      </div>
    </nav>
  )
}

export default Navbar
