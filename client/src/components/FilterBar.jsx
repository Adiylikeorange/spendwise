import { FiSearch, FiFilter, FiCalendar } from 'react-icons/fi'

const CATEGORIES = ['All', 'Food', 'Travel', 'Shopping', 'Bills', 'Entertainment', 'Health', 'Rent', 'Other']

function FilterBar({ filters, onChange }) {
  const update = (key, value) => {
    onChange({ ...filters, [key]: value, page: 1 })
  }

  return (
    <div className="filter-bar">
      <div className="filter-search">
        <FiSearch className="filter-icon" />
        <input
          type="text"
          placeholder="Search expenses..."
          value={filters.search || ''}
          onChange={(e) => update('search', e.target.value)}
        />
      </div>

      <div className="filter-group">
        <FiFilter className="filter-icon-sm" />
        <select
          value={filters.category || 'All'}
          onChange={(e) => update('category', e.target.value)}
        >
          {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
        </select>
      </div>

      <div className="filter-group">
        <FiCalendar className="filter-icon-sm" />
        <input
          type="date"
          value={filters.date_from || ''}
          onChange={(e) => update('date_from', e.target.value)}
          placeholder="From"
        />
        <span className="filter-dash">—</span>
        <input
          type="date"
          value={filters.date_to || ''}
          onChange={(e) => update('date_to', e.target.value)}
          placeholder="To"
        />
      </div>
    </div>
  )
}

export default FilterBar
