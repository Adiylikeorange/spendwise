import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { FiBarChart2, FiTrendingUp, FiDollarSign, FiClock, FiUser, FiLogOut } from 'react-icons/fi'

function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <div className="brand-icon"><FiDollarSign /></div>
        <div>
          <h1 className="brand-title">SpendWise</h1>
          <p className="brand-tagline">AI-Powered Spending Analyzer</p>
        </div>
      </div>

      <div className="navbar-right">
        {user && (
          <div className="navbar-links">
            <NavLink to="/" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`} end>
              <FiBarChart2 /><span>Dashboard</span>
            </NavLink>
            <NavLink to="/history" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              <FiClock /><span>History</span>
            </NavLink>
            <NavLink to="/prediction" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              <FiTrendingUp /><span>Prediction</span>
            </NavLink>
            <NavLink to="/profile" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
              <FiUser /><span>Profile</span>
            </NavLink>
          </div>
        )}

        {user && (
          <div className="navbar-user">
            <span className="user-greeting">Hi, {user.name?.split(' ')[0]}</span>
            <button className="btn-logout" onClick={handleLogout} title="Logout">
              <FiLogOut />
            </button>
          </div>
        )}
      </div>
    </nav>
  )
}

export default Navbar
