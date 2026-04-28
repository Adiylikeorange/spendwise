import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { authAPI } from '../api'
import { FiUser, FiMail, FiTarget, FiSave, FiLoader, FiCalendar } from 'react-icons/fi'
import toast from 'react-hot-toast'

function Profile() {
  const { user, updateUser } = useAuth()
  const [name, setName] = useState(user?.name || '')
  const [budget, setBudget] = useState(user?.monthly_budget || '')
  const [loading, setLoading] = useState(false)

  const handleSave = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await authAPI.updateProfile({
        name,
        monthly_budget: parseFloat(budget) || 0,
      })
      updateUser({ name, monthly_budget: parseFloat(budget) || 0 })
      toast.success('Profile updated!')
    } catch (err) {
      toast.error(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="profile-page">
      <div className="profile-hero">
        <div className="profile-avatar">
          {user?.name?.charAt(0)?.toUpperCase() || 'U'}
        </div>
        <h2>{user?.name}</h2>
        <p className="profile-email">{user?.email}</p>
      </div>

      <div className="glass-card profile-card">
        <h3 className="section-subtitle">Profile Settings</h3>
        <form className="profile-form" onSubmit={handleSave}>
          <div className="profile-field">
            <label><FiUser /> Name</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
          </div>

          <div className="profile-field">
            <label><FiMail /> Email</label>
            <input type="email" value={user?.email || ''} disabled />
          </div>

          <div className="profile-field">
            <label><FiTarget /> Monthly Budget (₹)</label>
            <input
              type="number"
              value={budget}
              onChange={(e) => setBudget(e.target.value)}
              placeholder="e.g. 30000"
            />
          </div>

          <div className="profile-field">
            <label><FiCalendar /> Member Since</label>
            <input type="text" value={user?.created_at?.split('T')[0] || 'N/A'} disabled />
          </div>

          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? <FiLoader className="spin" /> : <FiSave />}
            <span>{loading ? 'Saving...' : 'Save Changes'}</span>
          </button>
        </form>
      </div>
    </div>
  )
}

export default Profile
