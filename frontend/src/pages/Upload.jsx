import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { finsphereAPI } from '../utils/api'
import './auth.css'

function Upload() {
const [file, setFile] = useState(null)
const [analysis, setAnalysis] = useState(null)
const [loading, setLoading] = useState(false)
const [error, setError] = useState(null)
const navigate = useNavigate()

const isValidFileType = fileName =>
fileName.endsWith('.csv') || fileName.endsWith('.pdf')

const handleFileChange = e => {
const selectedFile = e.target.files[0]
if (selectedFile && isValidFileType(selectedFile.name)) {
setFile(selectedFile)
setAnalysis(null)
setError(null)
} else {
alert('Only CSV and PDF files are allowed!')
e.target.value = null
}
}

const handleDrop = e => {
e.preventDefault()
const droppedFile = e.dataTransfer.files[0]
if (droppedFile && isValidFileType(droppedFile.name)) {
setFile(droppedFile)
setAnalysis(null)
setError(null)
} else {
alert('Only CSV and PDF files are allowed!')
}
}

const handleDragOver = e => e.preventDefault()

const handleUpload = async () => {
if (!file) {
alert('Please select a CSV or PDF file first.')
return
}


setLoading(true)
setError(null)

try {
  const formData = new FormData()
  formData.append('file', file)

  const response = await finsphereAPI.uploadAndAnalyze(formData)
  setAnalysis(response.data.analysis)
  console.log('Analysis result:', response.data)
} catch (err) {
  setError(err.response?.data?.detail || 'Upload failed. Please try again.')
  console.error('Upload error:', err)
} finally {
  setLoading(false)
}


}

return ( <div className="upload-page"> <div className="upload-container-modern"> <h2 className="upload-title">📂 Upload Financial Data</h2>

    <div
      className={`upload-dropzone-modern ${file ? 'has-file' : ''}`}
      onDrop={handleDrop}
      onDragOver={handleDragOver}
    >
      <input
        type="file"
        accept=".csv,.pdf"
        onChange={handleFileChange}
        style={{ display: 'none' }}
        id="file-input"
      />

      {file ? (
        <p className="file-selected">
          Selected File: <strong>{file.name}</strong>
        </p>
      ) : (
        <>
          <p>Drag & drop your CSV or PDF here</p>
          <p className="or-text">or</p>
        </>
      )}

      <label htmlFor="file-input">
        <button
          type="button"
          className="btn-secondary"
          onClick={() => document.getElementById('file-input').click()}
        >
          Browse Files
        </button>
      </label>
    </div>

    <button
      onClick={handleUpload}
      disabled={loading || !file}
      className={`btn-primary-modern ${loading || !file ? 'disabled' : ''}`}
    >
      {loading ? 'Analyzing...' : 'Upload & Analyze'}
    </button>

    {error && (
      <div className="error-box">
        <strong>Error:</strong> {error}
      </div>
    )}

    {analysis && (
      <div className="results-modern">
        <h3>Analysis Results</h3>

        <div className="metrics">
          <div className="metric"><strong>Total Income:</strong> ₹{analysis.analysis?.total_income?.toLocaleString() || 'N/A'}</div>
          <div className="metric"><strong>Total Expenses:</strong> ₹{analysis.analysis?.total_expenses?.toLocaleString() || 'N/A'}</div>
          <div className="metric"><strong>Net Savings:</strong> ₹{analysis.analysis?.net_savings?.toLocaleString() || 'N/A'}</div>
          <div className="metric"><strong>Savings Rate:</strong> {analysis.analysis?.savings_rate || 'N/A'}%</div>
          <div className="metric"><strong>Financial Health Score:</strong> {analysis.analysis?.financial_health_score || 'N/A'}/10</div>
          <div className="metric"><strong>FairScore:</strong> {analysis.credit_score?.fair_score || 'N/A'}/850</div>
        </div>

        <button
          onClick={() => navigate('/dashboard')}
          className="btn-success-modern"
        >
          📊 View Full Dashboard
        </button>
      </div>
    )}
  </div>
</div>


)
}

export default Upload
