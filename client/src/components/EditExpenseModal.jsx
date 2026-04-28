import { useState, useEffect } from 'react'
import { FiX, FiSave, FiLoader } from 'react-icons/fi'
import { expensesAPI } from '../api'
import toast from 'react-hot-toast'

const CATEGORIES = ['Food', 'Travel', 'Shopping', 'Bills', 'Entertainment', 'Health', 'Rent', 'Other']

function EditExpenseModal({ expense, onClose, onSaved }) {
  const [amount, setAmount] = useState('')
  const [category, setCategory] = useState('')
  const [date, setDate] = useState('')
  const [description, setDescription] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (expense) {
      setAmount(expense.amount || '')
      setCategory(expense.category || 'Other')
      setDate(expense.date || '')
      setDescription(expense.description || '')
    }
  }, [expense])

  if (!expense) return null

  const handleSave = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await expensesAPI.update(expense.id, {
        amount: parseFloat(amount),
        category,
        date,
        description,
      })
      toast.success('Expense updated!')
      onSaved?.()
      onClose()
    } catch (err) {
      toast.error(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content glass-card" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>Edit Expense</h3>
          <button className="modal-close" onClick={onClose}><FiX /></button>
        </div>

        <form className="modal-form" onSubmit={handleSave}>
          <div className="modal-field">
            <label>Description</label>
            <input
              type="text"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
          </div>

          <div className="modal-row">
            <div className="modal-field">
              <label>Amount (₹)</label>
              <input
                type="number"
                step="0.01"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                required
              />
            </div>
            <div className="modal-field">
              <label>Category</label>
              <select value={category} onChange={(e) => setCategory(e.target.value)}>
                {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
              </select>
            </div>
          </div>

          <div className="modal-field">
            <label>Date</label>
            <input
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
              required
            />
          </div>

          <button type="submit" className="btn btn-primary btn-modal-save" disabled={loading}>
            {loading ? <FiLoader className="spin" /> : <FiSave />}
            <span>{loading ? 'Saving...' : 'Save Changes'}</span>
          </button>
        </form>
      </div>
    </div>
  )
}

export default EditExpenseModal
