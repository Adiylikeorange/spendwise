import { useState } from 'react'
import { FiTrendingUp, FiLoader } from 'react-icons/fi'
import { predictAPI } from '../api'

function Prediction() {
  const [months, setMonths] = useState('')
  const [result, setResult] = useState(null)
  const [habits, setHabits] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handlePredict = async (e) => {
    e.preventDefault()
    setError('')
    setResult(null)

    if (!months || months <= 0) {
      setError('Please enter a valid number of months')
      return
    }

    setLoading(true)
    try {
      const [predData, habitsData] = await Promise.all([
        predictAPI.predict(parseInt(months)),
        predictAPI.habits().catch(() => null),
      ])
      setResult(predData)
      setHabits(habitsData)
    } catch (err) {
      setError(err.message || 'Failed to get prediction')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="prediction-page">
      <div className="prediction-hero">
        <div className="prediction-icon-large"><FiTrendingUp /></div>
        <h2>Predict Future Spending</h2>
        <p className="prediction-desc">
          Our ML model uses EMA + weighted regression on your history to forecast spending.
        </p>
      </div>

      <div className="glass-card prediction-card">
        <form className="prediction-form" onSubmit={handlePredict}>
          <div className="prediction-input-group">
            <label htmlFor="months-input">Months Ahead</label>
            <input
              id="months-input" type="number" min="1" max="24"
              className="prediction-input" placeholder="e.g. 3"
              value={months} onChange={(e) => setMonths(e.target.value)} disabled={loading}
            />
          </div>
          <button type="submit" className="btn btn-primary btn-predict" disabled={loading}>
            {loading ? <FiLoader className="spin" /> : <FiTrendingUp />}
            <span>{loading ? 'Predicting...' : 'Predict'}</span>
          </button>
        </form>

        {error && <p className="prediction-error">{error}</p>}

        {result && (
          <div className="prediction-result fade-in">
            <p className="prediction-label">Estimated Spending</p>
            <h2 className="prediction-amount">₹{result.total?.toLocaleString(undefined, { maximumFractionDigits: 2 })}</h2>
            <div className="prediction-meta">
              <span className={`confidence-badge conf-${result.confidence}`}>{result.confidence} confidence</span>
              <span className="prediction-method">{result.method?.replace(/_/g, ' ')}</span>
            </div>

            {/* Per-category breakdown */}
            {result.by_category && Object.keys(result.by_category).length > 0 && (
              <div className="category-predictions">
                <h4>By Category</h4>
                <div className="cat-pred-grid">
                  {Object.entries(result.by_category).map(([cat, amt]) => (
                    <div key={cat} className="cat-pred-item">
                      <span className={`category-badge cat-${cat.toLowerCase()}`}>{cat}</span>
                      <span className="cat-pred-amount">₹{amt.toLocaleString()}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Spending Habits */}
      {habits?.habits?.length > 0 && (
        <div className="glass-card habits-card">
          <h3 className="section-subtitle">🧠 Spending Habits</h3>
          <div className="habits-list">
            {habits.habits.map((h, i) => (
              <div key={i} className="habit-item">
                <span className="habit-icon">{h.icon || '📊'}</span>
                <p>{h.message}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default Prediction
