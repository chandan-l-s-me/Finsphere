import React from 'react'
import { useNavigate } from 'react-router-dom'
import './auth.css'  // Using auth.css for basic input/button styles if needed

function Home() {
  const navigate = useNavigate()

  return (
    <div className="home-container">
      <div className="hero">
        <h1>Welcome to FinSphere</h1>
        <p>Your smart finance companion for managing money, tracking investments, and achieving your goals.</p>
        <div className="hero-buttons">
          <button className="btn-primary" onClick={() => navigate('/signup')}>
            Get Started
          </button>
          <button className="btn-secondary" onClick={() => navigate('/login')}>
            Login
          </button>
        </div>
      </div>

      <div className="features">
        <div className="feature-card">
          <h3>Track Expenses</h3>
          <p>Monitor your spending and stay on top of your budget easily.</p>
        </div>
        <div className="feature-card">
          <h3>Manage Investments</h3>
          <p>Keep track of your stocks, mutual funds, and other investments.</p>
        </div>
        <div className="feature-card">
          <h3>Financial Insights</h3>
          <p>Get smart analytics and suggestions to optimize your finances.</p>
        </div>
      </div>
    </div>
  )
}

export default Home
