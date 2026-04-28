import { useState, useEffect, useCallback } from 'react'
import {
  Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale,
  LinearScale, PointElement, LineElement, BarElement, Filler,
} from 'chart.js'
import { Pie, Line, Bar } from 'react-chartjs-2'
import { FiCalendar, FiDollarSign, FiTarget, FiTrendingDown, FiAlertTriangle, FiRefreshCw, FiActivity, FiZap } from 'react-icons/fi'
import { analyticsAPI } from '../api'
import StatCard from '../components/StatCard'
import ExpenseForm from '../components/ExpenseForm'
import ChatPanel from '../components/ChatPanel'

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, PointElement, LineElement, BarElement, Filler)

const CHART_COLORS = [
  '#6366f1', '#8b5cf6', '#ec4899', '#f43f5e',
  '#f97316', '#eab308', '#22c55e', '#14b8a6',
  '#06b6d4', '#3b82f6',
]

function Dashboard() {
  const [analysis, setAnalysis] = useState(null)
  const [comparison, setComparison] = useState(null)
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)

  const loadAll = useCallback(async () => {
    setLoading(true)
    try {
      const [summaryData, compData, alertData] = await Promise.all([
        analyticsAPI.summary(),
        analyticsAPI.comparison().catch(() => null),
        analyticsAPI.alerts().catch(() => ({ alerts: [] })),
      ])
      setAnalysis(summaryData)
      setComparison(compData)
      setAlerts(alertData.alerts || [])
    } catch (err) {
      console.error('Dashboard load error:', err)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadAll()
  }, [loadAll])

  const pieData = analysis?.categories && Object.keys(analysis.categories).length > 0 ? {
    labels: Object.keys(analysis.categories),
    datasets: [{
      data: Object.values(analysis.categories),
      backgroundColor: CHART_COLORS.slice(0, Object.keys(analysis.categories).length),
      borderWidth: 0, hoverOffset: 8,
    }],
  } : null

  const trendData = analysis?.trend?.length ? {
    labels: analysis.trend.map(t => t.date),
    datasets: [{
      label: 'Daily Spending',
      data: analysis.trend.map(t => t.amount),
      borderColor: '#8b5cf6',
      backgroundColor: 'rgba(139, 92, 246, 0.1)',
      fill: true, tension: 0.4,
      pointBackgroundColor: '#8b5cf6', pointBorderColor: '#1a1a3e',
      pointBorderWidth: 2, pointRadius: 4, pointHoverRadius: 6,
    }],
  } : null

  const barData = comparison?.categories ? {
    labels: Object.keys(comparison.categories),
    datasets: [
      {
        label: 'This Month',
        data: Object.values(comparison.categories).map(c => c.this_month),
        backgroundColor: 'rgba(99, 102, 241, 0.8)',
        borderRadius: 6,
      },
      {
        label: 'Last Month',
        data: Object.values(comparison.categories).map(c => c.last_month),
        backgroundColor: 'rgba(99, 102, 241, 0.25)',
        borderRadius: 6,
      },
    ],
  } : null

  const chartOpts = {
    responsive: true, maintainAspectRatio: false,
    plugins: {
      legend: { position: 'bottom', labels: { color: '#a0a0cc', padding: 16, usePointStyle: true, font: { family: 'Inter', size: 12 } } },
    },
  }
  const lineOpts = {
    ...chartOpts,
    scales: {
      x: { grid: { color: 'rgba(100,100,200,0.08)' }, ticks: { color: '#666699', font: { family: 'Inter', size: 11 } } },
      y: { grid: { color: 'rgba(100,100,200,0.08)' }, ticks: { color: '#666699', font: { family: 'Inter', size: 11 }, callback: v => `₹${v}` } },
    },
  }
  const barOpts = {
    ...lineOpts,
    plugins: { ...chartOpts.plugins, legend: { ...chartOpts.plugins.legend, position: 'top' } },
  }

  return (
    <div className="dashboard-layout">
      <div className="dashboard-main">
        <section className="glass-card">
          <h2 className="section-title"><FiDollarSign /> Add Expense</h2>
          <ExpenseForm onExpenseAdded={loadAll} />
        </section>

        {/* Smart Alerts */}
        {alerts.length > 0 && (
          <section className="alerts-section">
            {alerts.map((alert, i) => (
              <div key={i} className="alert-card glass-card">
                <FiZap className="alert-icon" />
                <p>{alert.message}</p>
              </div>
            ))}
          </section>
        )}

        {/* Stats */}
        <section className="stats-grid">
          <StatCard title="Monthly" value={`₹${analysis?.monthly?.toLocaleString() || 0}`} icon={<FiCalendar />} color="#6366f1" loading={loading} />
          <StatCard title="Yearly" value={`₹${analysis?.yearly?.toLocaleString() || 0}`} icon={<FiDollarSign />} color="#8b5cf6" loading={loading} />
          <StatCard title="Budget" value={`₹${analysis?.budget?.toLocaleString() || 0}`} icon={<FiTarget />} color="#22c55e" loading={loading} />
          <StatCard title="Savings Potential" value={`₹${analysis?.savings?.toLocaleString() || 0}`} icon={<FiTrendingDown />} color="#f97316" loading={loading} />
          <StatCard title="Daily Average" value={`₹${analysis?.daily_average?.toLocaleString() || 0}`} icon={<FiActivity />} color="#ec4899" loading={loading} />
          <StatCard
            title="vs Last Month"
            value={comparison ? `${comparison.change_percent > 0 ? '+' : ''}${comparison.change_percent}%` : '—'}
            icon={comparison?.change_percent > 0 ? <FiAlertTriangle /> : <FiTrendingDown />}
            color={comparison?.change_percent > 0 ? '#f43f5e' : '#22c55e'}
            loading={loading}
          />
        </section>

        {/* Charts */}
        {!loading && analysis && (
          <div className="charts-grid">
            {pieData && (
              <section className="glass-card chart-container">
                <h3 className="section-subtitle">Category Breakdown</h3>
                <div className="chart-wrapper pie-wrapper"><Pie data={pieData} options={chartOpts} /></div>
              </section>
            )}
            {trendData && (
              <section className="glass-card chart-container">
                <h3 className="section-subtitle">Spending Trend</h3>
                <div className="chart-wrapper line-wrapper"><Line data={trendData} options={lineOpts} /></div>
              </section>
            )}
          </div>
        )}

        {/* Bar Chart — Month Comparison */}
        {barData && (
          <section className="glass-card chart-container">
            <h3 className="section-subtitle">📊 This Month vs Last Month</h3>
            <div className="chart-wrapper line-wrapper"><Bar data={barData} options={barOpts} /></div>
          </section>
        )}

        {/* AI Insight */}
        {analysis?.insight && (
          <section className="glass-card insight-card">
            <h3 className="section-subtitle">💡 AI Insight</h3>
            <p className="insight-text">{analysis.insight}</p>
            {analysis.pattern && <p className="pattern-text">{analysis.pattern}</p>}
            {analysis.anomaly && (
              <div className="anomaly-alert"><FiAlertTriangle /><span>{analysis.anomaly}</span></div>
            )}
            <button className="btn btn-refresh" onClick={loadAll}><FiRefreshCw /> Refresh</button>
          </section>
        )}
      </div>

      <aside className="dashboard-aside">
        <ChatPanel />
      </aside>
    </div>
  )
}

export default Dashboard
