import { useState } from 'react'
import { FiPlus, FiLoader } from 'react-icons/fi'
import { expensesAPI } from '../api'
import toast from 'react-hot-toast'

function ExpenseForm({ onExpenseAdded }) {
  const [description, setDescription] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!description.trim()) return

    setLoading(true)
    try {
      const data = await expensesAPI.add(description)
      toast.success(`₹${data.amount} added to ${data.category}`)
      setDescription('')
      onExpenseAdded?.()
    } catch (err) {
      toast.error(err.message || 'Failed to add expense')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="expense-form" onSubmit={handleSubmit}>
      <div className="form-input-wrapper">
        <input
          type="text"
          className="expense-input"
          placeholder='Describe your expense — e.g. "pizza 300" or "uber ride 150"'
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          disabled={loading}
        />
        <button type="submit" className="btn btn-primary expense-submit" disabled={loading || !description.trim()}>
          {loading ? <FiLoader className="spin" /> : <FiPlus />}
          <span>{loading ? 'Adding...' : 'Add Expense'}</span>
        </button>
      </div>
      <p className="form-hint">Type a description with an amount — AI will auto-categorize it</p>
    </form>
  )
}

export default ExpenseForm
