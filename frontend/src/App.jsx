import { useState } from 'react'
import axios from 'axios'
import Chart from './components/Chart'
import UserList from './components/UserList'
import './App.css'

function App() {
  const [file, setFile] = useState(null)
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [dragActive, setDragActive] = useState(false)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0])
      setError(null)
    }
  }

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setError(null)
    }
  }

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file first')
      return
    }

    setLoading(true)
    setError(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await axios.post('http://localhost:8000/api/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })

      if (response.data.success) {
        setAnalysis(response.data.analysis)
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to analyze chat file')
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setFile(null)
    setAnalysis(null)
    setError(null)
  }

  return (
    <div className="app">
      <header className="header">
        <h1>WhatsApp Chat Analyzer</h1>
        <p>Upload your WhatsApp chat export to analyze group activity</p>
      </header>

      <main className="main">
        {!analysis ? (
          <div className="upload-section">
            <div
              className={`drop-zone ${dragActive ? 'active' : ''} ${file ? 'has-file' : ''}`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
            >
              <input
                type="file"
                accept=".txt"
                onChange={handleFileChange}
                id="file-input"
                className="file-input"
              />
              <label htmlFor="file-input" className="file-label">
                {file ? (
                  <>
                    <span className="file-icon">📄</span>
                    <span className="file-name">{file.name}</span>
                    <span className="file-size">({(file.size / 1024).toFixed(1)} KB)</span>
                  </>
                ) : (
                  <>
                    <span className="upload-icon">📤</span>
                    <span>Drop your WhatsApp chat export here</span>
                    <span className="browse-text">or click to browse</span>
                  </>
                )}
              </label>
            </div>

            {error && <div className="error-message">{error}</div>}

            <button
              className="upload-btn"
              onClick={handleUpload}
              disabled={!file || loading}
            >
              {loading ? 'Analyzing...' : 'Analyze Chat'}
            </button>
          </div>
        ) : (
          <div className="results-section">
            <div className="stats-summary">
              <div className="stat-card">
                <span className="stat-value">{analysis.total_messages}</span>
                <span className="stat-label">Total Messages</span>
              </div>
              <div className="stat-card">
                <span className="stat-value">{analysis.total_users}</span>
                <span className="stat-label">Total Users</span>
              </div>
              <div className="stat-card">
                <span className="stat-value">{analysis.active_4_days_users.length}</span>
                <span className="stat-label">Active 4+ Days</span>
              </div>
            </div>

            <div className="chart-section">
              <h2>Activity Over Last 7 Days</h2>
              <Chart data={analysis.chart_data} />
              <div className="chart-legend">
                <div className="legend-item">
                  <span className="legend-color blue"></span>
                  <span>Active Users (sent messages)</span>
                </div>
                <div className="legend-item">
                  <span className="legend-color orange"></span>
                  <span>New Users (joined)</span>
                </div>
              </div>
            </div>

            <UserList users={analysis.active_4_days_users} />

            <button className="reset-btn" onClick={handleReset}>
              Analyze Another Chat
            </button>
          </div>
        )}
      </main>
    </div>
  )
}

export default App
