import { INDIAN_STATES, CATEGORIES, OCCUPATIONS } from '../../constants/profileOptions'
import { useLanguage } from '../../context/LanguageContext'

export default function SearchFilters({ filters, onChange }) {
  const { t } = useLanguage()
  function update(key, value) {
    onChange({ ...filters, [key]: value })
  }

  const selectClass = 'form-select py-2 text-sm'

  return (
    <div className="gov-card p-4">
      <p className="text-sm font-medium text-gov-text mb-3">{t('search.filterTitle')}</p>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div>
          <label className="text-xs text-gov-muted mb-1 block" htmlFor="filter-state">{t('search.state')}</label>
          <select id="filter-state" value={filters.state} onChange={(e) => update('state', e.target.value)} className={selectClass}>
            <option value="">{t('search.anyState')}</option>
            {INDIAN_STATES.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
        <div>
          <label className="text-xs text-gov-muted mb-1 block" htmlFor="filter-category">{t('search.category')}</label>
          <select id="filter-category" value={filters.category} onChange={(e) => update('category', e.target.value)} className={selectClass}>
            <option value="">{t('search.anyCategory')}</option>
            {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div>
          <label className="text-xs text-gov-muted mb-1 block" htmlFor="filter-occupation">{t('search.occupation')}</label>
          <select id="filter-occupation" value={filters.occupation} onChange={(e) => update('occupation', e.target.value)} className={selectClass}>
            <option value="">All occupations</option>
            {OCCUPATIONS.map((occupation) => <option key={occupation} value={occupation}>{occupation}</option>)}
          </select>
        </div>
      </div>
    </div>
  )
}
