import { useState, useEffect, useCallback } from 'react'
import { FiEdit2, FiTrash2, FiChevronLeft, FiChevronRight } from 'react-icons/fi'
import { expensesAPI } from '../api'
import FilterBar from '../components/FilterBar'
import EditExpenseModal from '../components/EditExpenseModal'
import toast from 'react-hot-toast'

function History() {
  const [data, setData] = useState({ expenses: [], total: 0, page: 1, pages: 0 })
  const [filters, setFilters] = useState({ page: 1, limit: 15, category: 'All', search: '', date_from: '', date_to: '' })
  const [loading, setLoading] = useState(false)
  const [editingExpense, setEditingExpense] = useState(null)

  const loadExpenses = useCallback(async () => {
    setLoading(true)
    try {
      const params = {}
      if (filters.page) params.page = filters.page
      if (filters.limit) params.limit = filters.limit
      if (filters.category && filters.category !== 'All') params.category = filters.category
      if (filters.search) params.search = filters.search
      if (filters.date_from) params.date_from = filters.date_from
      if (filters.date_to) params.date_to = filters.date_to

      const result = await expensesAPI.list(params)
      setData(result)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }, [filters])

  useEffect(() => {
    loadExpenses()
  }, [loadExpenses])

  const handleDelete = async (expense) => {
    if (!confirm(`Delete ₹${expense.amount} (${expense.category})?`)) return
    try {
      await expensesAPI.delete(expense.id)
      toast.success('Expense deleted')
      loadExpenses()
    } catch (err) {
      toast.error(err.message)
    }
  }

  const goToPage = (page) => {
    setFilters(prev => ({ ...prev, page }))
  }

  return (
    <div className="history-page">
      <div className="page-header">
        <h1>📋 Transaction History</h1>
        <span className="header-count">{data.total} transactions</span>
      </div>

      <FilterBar filters={filters} onChange={setFilters} />

      <div className="glass-card">
        {loading ? (
          <div className="loading-state">
            <div className="loading-spinner" />
            <p>Loading transactions...</p>
          </div>
        ) : data.expenses.length === 0 ? (
          <p className="empty-state">No expenses found matching your filters.</p>
        ) : (
          <div className="history-table-wrapper">
            <table className="history-table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Description</th>
                  <th>Amount</th>
                  <th>Category</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {data.expenses.map((item) => (
                  <tr key={item.id} className="history-row">
                    <td>{item.date}</td>
                    <td className="desc-cell">{item.description || '—'}</td>
                    <td className="amount-cell">₹{Number(item.amount).toLocaleString()}</td>
                    <td>
                      <span className={`category-badge cat-${item.category?.toLowerCase()}`}>
                        {item.category}
                      </span>
                    </td>
                    <td className="actions-cell">
                      <button
                        className="action-btn edit-btn"
                        onClick={() => setEditingExpense(item)}
                        title="Edit"
                      >
                        <FiEdit2 />
                      </button>
                      <button
                        className="action-btn delete-btn"
                        onClick={() => handleDelete(item)}
                        title="Delete"
                      >
                        <FiTrash2 />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination */}
        {data.pages > 1 && (
          <div className="pagination">
            <button
              className="pagination-btn"
              onClick={() => goToPage(data.page - 1)}
              disabled={data.page <= 1}
            >
              <FiChevronLeft />
            </button>
            {Array.from({ length: Math.min(data.pages, 7) }, (_, i) => {
              let pageNum
              if (data.pages <= 7) {
                pageNum = i + 1
              } else if (data.page <= 4) {
                pageNum = i + 1
              } else if (data.page >= data.pages - 3) {
                pageNum = data.pages - 6 + i
              } else {
                pageNum = data.page - 3 + i
              }
              return (
                <button
                  key={pageNum}
                  className={`pagination-btn ${pageNum === data.page ? 'active' : ''}`}
                  onClick={() => goToPage(pageNum)}
                >
                  {pageNum}
                </button>
              )
            })}
            <button
              className="pagination-btn"
              onClick={() => goToPage(data.page + 1)}
              disabled={data.page >= data.pages}
            >
              <FiChevronRight />
            </button>
          </div>
        )}
      </div>

      <EditExpenseModal
        expense={editingExpense}
        onClose={() => setEditingExpense(null)}
        onSaved={loadExpenses}
      />
    </div>
  )
}

export default History
