import React from 'react'
import { useNavigate } from 'react-router-dom'
import './auth.css'

function Home() {
const navigate = useNavigate()

return ( <div className="home-container"> <h1>Welcome to FinSphere!</h1> <p className="home-subtitle">AI-Powered Financial Analysis Platform</p> <p className="home-description">
Upload your transaction data and get instant AI-powered insights,
credit scoring, and personalized investment recommendations. </p>

  <div className="home-buttons">
    <button onClick={() => navigate('/upload')} className="btn-primary">
      Get Started
    </button>
    <button onClick={() => navigate('/dashboard')} className="btn-success">
      View Dashboard
    </button>
  </div>

  <div className="home-features">
    <h3>Features</h3>
    <div className="feature-grid">
      <div className="feature-card">
        <h4>Financial Analysis</h4>
        <p>Comprehensive income, expenses, and savings analysis</p>
      </div>
      <div className="feature-card">
        <h4>AI Insights</h4>
        <p>Powered by Google Gemini AI</p>
      </div>
      <div className="feature-card">
        <h4>FairScore</h4>
        <p>Blockchain-ready credit scoring</p>
      </div>
      <div className="feature-card">
        <h4>Investment Advice</h4>
        <p>Personalized mutual fund and insurance recommendations</p>
      </div>
    </div>
  </div>
</div>


)
}

export default Home
