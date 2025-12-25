import React, { useState, useEffect } from 'react';
import { Shield, Lock, AlertCircle, CheckCircle, Eye, EyeOff, BarChart3, Wifi, WifiOff } from 'lucide-react';

// --- PURE CSS STYLES ---
const styles = `
/* Global and Background Styles */
.app-container {
  min-height: 100vh;
  background: linear-gradient(to bottom right, #0F172A 0%, #5A1F8C 50%, #0F172A 100%);
  padding: 2rem;
  font-family: 'Inter', sans-serif;
}

.app-content {
  max-width: 56rem;
  margin: 0 auto;
}

/* Header */
.header {
  text-align: center;
  margin-bottom: 2rem;
}

.header-title {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.header-title h1 {
  font-size: 2.25rem;
  font-weight: 700;
  color: white;
}

.header p {
  color: #C0A0FF;
}

/* Backend Status Badge */
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border-radius: 9999px;
  font-size: 0.875rem;
  font-weight: 600;
  margin-bottom: 1rem;
}

.status-online {
  background-color: rgba(16, 185, 129, 0.2);
  color: #10B981;
  border: 1px solid #10B981;
}

.status-offline {
  background-color: rgba(239, 68, 68, 0.2);
  color: #EF4444;
  border: 1px solid #EF4444;
}

.status-checking {
  background-color: rgba(251, 191, 36, 0.2);
  color: #FBC02D;
  border: 1px solid #FBC02D;
}

/* Main Card Container */
.card {
  background-color: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-radius: 1rem;
  padding: 2rem;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5), 0 8px 10px -6px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.2);
}

/* Error/Warning Messages */
.alert {
  padding: 1rem;
  border-radius: 0.75rem;
  margin-bottom: 1.5rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.alert-error {
  background-color: rgba(239, 68, 68, 0.2);
  border: 1px solid #EF4444;
  color: #FCA5A5;
}

.alert-warning {
  background-color: rgba(251, 191, 36, 0.2);
  border: 1px solid #FBC02D;
  color: #FDE68A;
}

/* Input Styles */
.input-group {
  margin-bottom: 1.5rem;
}

.input-label {
  display: block;
  color: white;
  font-weight: 600;
  margin-bottom: 0.75rem;
}

.input-wrapper {
  position: relative;
}

.input-icon {
  position: absolute;
  left: 1rem;
  top: 50%;
  transform: translateY(-50%);
  color: #B490FF;
  width: 1.25rem;
  height: 1.25rem;
}

.input-field {
  width: 100%;
  padding: 1rem 3rem 1rem 3rem;
  background-color: rgba(255, 255, 255, 0.9);
  border-radius: 0.75rem;
  border: 2px solid #B490FF;
  font-size: 1.125rem;
  transition: border-color 0.2s;
  box-sizing: border-box;
}

.input-field:focus {
  border-color: #8B5CF6;
  outline: none;
}

.input-field:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.toggle-button {
  position: absolute;
  right: 1rem;
  top: 50%;
  transform: translateY(-50%);
  color: #7C3AED;
  cursor: pointer;
  background: none;
  border: none;
  padding: 0;
}

.toggle-button:hover {
  color: #6D28D9;
}

.toggle-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Strength Bar */
.strength-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.strength-header span:first-child {
  color: white;
  font-weight: 600;
}

.strength-header span:last-child {
  color: white;
  font-weight: 700;
  font-size: 1.25rem;
}

.progress-bar-bg {
  width: 100%;
  background-color: #374151;
  border-radius: 9999px;
  height: 1rem;
  overflow: hidden;
}

.progress-bar-fill {
  height: 100%;
  transition: width 0.5s;
  border-radius: 9999px;
}

.strength-labels {
  display: flex;
  justify-content: space-between;
  margin-top: 0.5rem;
  font-size: 0.75rem;
  color: #C0A0FF;
}

/* Info Grids */
.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.info-item {
  background-color: rgba(255, 255, 255, 0.05);
  border-radius: 0.75rem;
  padding: 1rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.icon-text-group {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.info-item .icon-text-group span {
  color: white;
  font-weight: 600;
}

.info-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #B490FF;
}

/* Algorithm Scores & Features */
.scores-card-inner {
  background-color: rgba(255, 255, 255, 0.05);
  border-radius: 0.75rem;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.scores-header {
  color: white;
  font-weight: 600;
  font-size: 1.125rem;
  margin-bottom: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.score-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.score-item-header {
  display: flex;
  justify-content: space-between;
  font-size: 0.875rem;
  margin-bottom: 0.25rem;
  color: #C0A0FF;
}

.score-value {
  color: white;
  font-weight: 600;
}

.score-progress-bg {
  width: 100%;
  background-color: #374151;
  border-radius: 9999px;
  height: 0.5rem;
}

.score-progress-fill {
  height: 100%;
  border-radius: 9999px;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
}

.feature-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.feature-item-label {
  color: #C0A0FF;
  font-size: 0.875rem;
}

.feature-item-value-group {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

/* Loading Spinner */
.spinner {
  display: inline-block;
  width: 1rem;
  height: 1rem;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Color Classes */
.bg-red { background-color: #EF4444; }
.bg-orange { background-color: #F97316; }
.bg-yellow { background-color: #F59E0B; }
.bg-green { background-color: #10B981; }
.bg-emerald { background-color: #059669; }
.bg-blue-score { background-color: #3B82F6; }
.bg-green-score { background-color: #10B981; }
.bg-purple-score { background-color: #8B5CF6; }

.text-green-icon { color: #4ADE80; }
.text-red-icon { color: #F87171; }

/* About Section */
.about-card {
  margin-top: 2rem;
  background-color: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border-radius: 0.75rem;
  padding: 1.5rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.about-card h3 {
  color: white;
  font-weight: 600;
  font-size: 1.125rem;
  margin-bottom: 0.75rem;
}

.about-card p {
  color: #C0A0FF;
  margin-bottom: 0.5rem;
}

.about-card ul {
  color: #C0A0FF;
  list-style-type: disc;
  padding-left: 2rem;
}

.about-card ul li {
  margin-bottom: 0.25rem;
}

.about-card .mt-3 {
  margin-top: 0.75rem;
}

.code-block {
  background-color: rgba(0, 0, 0, 0.3);
  padding: 1rem;
  border-radius: 0.5rem;
  margin-top: 0.75rem;
  color: #C0A0FF;
  font-family: monospace;
  font-size: 0.875rem;
  overflow-x: auto;
}

/* Responsiveness */
@media (max-width: 768px) {
  .app-container { padding: 1rem; }
  .header-title h1 { font-size: 1.75rem; }
  .card { padding: 1rem; }
  .info-grid, .features-grid { grid-template-columns: repeat(1, 1fr); }
}
`;

// API Configuration - CHANGE THIS TO YOUR BACKEND URL
const API_BASE_URL = 'http://localhost:5000';

const FeatureItem = ({ label, value, isGood }) => (
  <div className="feature-item">
    <span className="feature-item-label">{label}</span>
    <div className="feature-item-value-group">
      <span className="score-value">{value}</span>
      {isGood ? (
        <CheckCircle style={{ width: '1rem', height: '1rem' }} className="text-green-icon" />
      ) : (
        <AlertCircle style={{ width: '1rem', height: '1rem' }} className="text-red-icon" />
      )}
    </div>
  </div>
);

const App = () => {
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [prediction, setPrediction] = useState(null);
  const [features, setFeatures] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [backendStatus, setBackendStatus] = useState('checking'); // 'online', 'offline', 'checking'

  // Check backend health on mount and periodically
  useEffect(() => {
    checkBackendHealth();
    const interval = setInterval(checkBackendHealth, 10000); // Check every 10 seconds
    return () => clearInterval(interval);
  }, []);

  const checkBackendHealth = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/health`, {
        method: 'GET',
        signal: AbortSignal.timeout(5000)
      });
      
      if (response.ok) {
        setBackendStatus('online');
        setError(null);
      } else {
        setBackendStatus('offline');
      }
    } catch (err) {
      setBackendStatus('offline');
      console.error('Backend health check failed:', err);
    }
  };

  const handlePasswordChange = async (e) => {
    const pwd = e.target.value;
    setPassword(pwd);

    if (pwd.length === 0) {
      setPrediction(null);
      setFeatures(null);
      setError(null);
      return;
    }

    // Check if backend is available
    if (backendStatus === 'offline') {
      setError('Backend API is not available. Please start the backend server.');
      setPrediction(null);
      setFeatures(null);
      return;
    }

    // Call backend API
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/predict`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ password: pwd }),
        signal: AbortSignal.timeout(10000) // 10 second timeout
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      const data = await response.json();

      if (data.status === 'error') {
        throw new Error(data.message);
      }

      // Map the backend response to our frontend format
      const strengthLevelMap = {
        'Very Weak': 0,
        'Weak': 1,
        'Moderate': 2,
        'Strong': 3,
        'Very Strong': 4
      };

      const colorMap = {
        0: 'bg-red',
        1: 'bg-orange',
        2: 'bg-yellow',
        3: 'bg-green',
        4: 'bg-emerald'
      };

      const crackTimeMap = {
        0: 'Instant',
        1: '< 1 minute',
        2: '~ 1 hour',
        3: '~ 1 month',
        4: '> 100 years'
      };

      const level = strengthLevelMap[data.strength];

      setPrediction({
        strength: data.strength,
        level: level,
        colorClass: colorMap[level],
        crackTime: crackTimeMap[level],
        predictions: data.predictions
      });

      setFeatures(data.features);
      setError(null);

    } catch (err) {
      console.error('Prediction error:', err);
      setError(err.message || 'Failed to connect to backend API');
      setPrediction(null);
      setFeatures(null);
      setBackendStatus('offline');
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <style>{styles}</style>
      
      <div className="app-container">
        <div className="app-content">
          <div className="header">
            <div className="header-title">
              <Shield style={{ width: '3rem', height: '3rem', color: '#B490FF' }} />
              <h1>Password Strength Predictor</h1>
            </div>
            <p>Using Machine Learning with Multiple Algorithms</p>
            
            {/* Backend Status Indicator */}
            <div style={{ marginTop: '1rem' }}>
              {backendStatus === 'online' && (
                <div className="status-badge status-online">
                  <Wifi style={{ width: '1rem', height: '1rem' }} />
                  Backend Connected
                </div>
              )}
              {backendStatus === 'offline' && (
                <div className="status-badge status-offline">
                  <WifiOff style={{ width: '1rem', height: '1rem' }} />
                  Backend Offline
                </div>
              )}
              {backendStatus === 'checking' && (
                <div className="status-badge status-checking">
                  <div className="spinner" />
                  Checking Connection...
                </div>
              )}
            </div>
          </div>

          <div className="card">
            {/* Error Alert */}
            {error && (
              <div className="alert alert-error">
                <AlertCircle style={{ width: '1.5rem', height: '1.5rem' }} />
                <div>
                  <strong>Error:</strong> {error}
                  {backendStatus === 'offline' && (
                    <div style={{ marginTop: '0.5rem', fontSize: '0.875rem' }}>
                      Start your backend with: <code>python complete.py --api</code>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Warning when backend is offline */}
            {backendStatus === 'offline' && !error && (
              <div className="alert alert-warning">
                <AlertCircle style={{ width: '1.5rem', height: '1.5rem' }} />
                <div>
                  <strong>Warning:</strong> Backend API is not running. Predictions will not work.
                </div>
              </div>
            )}

            <div className="input-group">
              <label className="input-label">Enter Password</label>
              <div className="input-wrapper">
                <Lock className="input-icon" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={handlePasswordChange}
                  placeholder="Type your password here..."
                  className="input-field"
                  disabled={backendStatus === 'offline'}
                />
                <button
                  onClick={() => setShowPassword(!showPassword)}
                  className="toggle-button"
                  disabled={backendStatus === 'offline'}
                >
                  {showPassword ? 
                    <EyeOff style={{ width: '1.25rem', height: '1.25rem' }} /> : 
                    <Eye style={{ width: '1.25rem', height: '1.25rem' }} />
                  }
                </button>
              </div>
              {loading && (
                <div style={{ marginTop: '0.5rem', color: '#C0A0FF', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <div className="spinner" />
                  Analyzing password...
                </div>
              )}
            </div>

            {prediction && features && !loading && (
              <>
                <div className="input-group">
                  <div className="strength-header">
                    <span>Strength Level</span>
                    <span>{prediction.strength}</span>
                  </div>
                  <div className="progress-bar-bg">
                    <div
                      className={`progress-bar-fill ${prediction.colorClass}`}
                      style={{ width: `${(prediction.level + 1) * 20}%` }}
                    />
                  </div>
                  <div className="strength-labels">
                    <span>Very Weak</span>
                    <span>Weak</span>
                    <span>Moderate</span>
                    <span>Strong</span>
                    <span>Very Strong</span>
                  </div>
                </div>

                <div className="info-grid">
                  <div className="info-item">
                    <div className="icon-text-group">
                      <AlertCircle style={{ width: '1.25rem', height: '1.25rem', color: '#B490FF' }} />
                      <span>Estimated Crack Time</span>
                    </div>
                    <p className="info-value">{prediction.crackTime}</p>
                  </div>
                  <div className="info-item">
                    <div className="icon-text-group">
                      <BarChart3 style={{ width: '1.25rem', height: '1.25rem', color: '#B490FF' }} />
                      <span>Password Length</span>
                    </div>
                    <p className="info-value">{features.length}</p>
                  </div>
                </div>

                <div className="scores-card-inner">
                  <h3 className="scores-header">
                    <BarChart3 style={{ width: '1.25rem', height: '1.25rem', color: 'white' }} />
                    ML Model Predictions
                  </h3>
                  <div className="score-list">
                    {Object.entries(prediction.predictions).map(([model, strength]) => {
                      const strengthLevel = { 'Very Weak': 0, 'Weak': 1, 'Moderate': 2, 'Strong': 3, 'Very Strong': 4 }[strength];
                      return (
                        <div key={model}>
                          <div className="score-item-header">
                            <span>{model}</span>
                            <span className="score-value">{strength}</span>
                          </div>
                          <div className="score-progress-bg">
                            <div
                              className={`score-progress-fill ${strengthLevel <= 1 ? 'bg-red' : strengthLevel === 2 ? 'bg-yellow' : 'bg-green-score'}`}
                              style={{ width: `${(strengthLevel + 1) * 20}%` }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>

                <div className="scores-card-inner" style={{ marginBottom: '0' }}>
                  <h3 className="scores-header">Password Features</h3>
                  <div className="features-grid">
                    <FeatureItem label="Length" value={features.length} isGood={features.length >= 12} />
                    <FeatureItem label="Character Types" value={features.char_type_count} isGood={features.char_type_count >= 3} />
                    <FeatureItem label="Entropy" value={features.entropy.toFixed(2)} isGood={features.entropy > 3} />
                    <FeatureItem label="Lowercase" value={features.lowercase_count} isGood={features.has_lowercase === 1} />
                    <FeatureItem label="Uppercase" value={features.uppercase_count} isGood={features.has_uppercase === 1} />
                    <FeatureItem label="Digits" value={features.digit_count} isGood={features.has_digit === 1} />
                    <FeatureItem label="Special Chars" value={features.special_count} isGood={features.has_special === 1} />
                    <FeatureItem label="No Consecutive" value={features.has_consecutive_chars ? "No" : "Yes"} isGood={!features.has_consecutive_chars} />
                    <FeatureItem label="No Sequential" value={features.has_sequential_chars ? "No" : "Yes"} isGood={!features.has_sequential_chars} />
                    <FeatureItem label="No Common Patterns" value={features.has_common_pattern ? "No" : "Yes"} isGood={!features.has_common_pattern} />
                  </div>
                </div>
              </>
            )}
          </div>

          <div className="about-card">
            <h3>About This Project</h3>
            <p>
              This password strength predictor uses an ensemble of machine learning algorithms trained on real password datasets:
            </p>
            <ul>
              <li><strong>Random Forest</strong> - Tree-based ensemble method</li>
              <li><strong>Gradient Boosting</strong> - Advanced boosting algorithm</li>
              <li><strong>Logistic Regression</strong> - Linear classification model</li>
              <li><strong>Support Vector Machine (SVM)</strong> - Kernel-based classifier</li>
              <li><strong>Naive Bayes</strong> - Probabilistic classifier</li>
              <li><strong>Decision Tree</strong> - Single tree classifier</li>
            </ul>
            <p className="mt-3">
              The model extracts 25+ features including length, character types, entropy, patterns, and common vulnerabilities.
            </p>
            
            <h3 style={{ marginTop: '1.5rem' }}>Setup Instructions</h3>
            <p>To use this application, you need to start the backend server:</p>
            <div className="code-block">
              # Install dependencies<br/>
              pip install pandas numpy scikit-learn flask flask-cors<br/>
              <br/>
              # Start the backend API<br/>
              python complete.py --api
            </div>
            <p className="mt-3">
              The backend will run on <strong>http://localhost:5000</strong> by default.
            </p>
          </div>
        </div>
      </div>
    </>
  );
};

export default App;