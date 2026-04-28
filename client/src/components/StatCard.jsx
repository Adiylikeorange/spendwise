function StatCard({ title, value, icon, color, loading }) {
  return (
    <div className="stat-card" style={{ '--accent': color }}>
      <div className="stat-card-icon" style={{ background: `${color}20`, color }}>
        {icon}
      </div>
      <div className="stat-card-content">
        <p className="stat-card-title">{title}</p>
        {loading ? (
          <div className="skeleton skeleton-text" />
        ) : (
          <h3 className="stat-card-value">{value}</h3>
        )}
      </div>
      <div className="stat-card-glow" style={{ background: color }} />
    </div>
  )
}

export default StatCard
