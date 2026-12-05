import { MapPin, Calendar, ArrowRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import GovCard from '../ui/GovCard'
import { useLanguage } from '../../context/LanguageContext'

export default function SchemeCard({ scheme, explanation }) {
  const { t } = useLanguage()
  const deadline = scheme.deadline ? new Date(scheme.deadline) : null
  const isUrgent = deadline && (deadline - Date.now()) < 30 * 24 * 60 * 60 * 1000
  const eligibilityStatus = scheme.status

  return (
    <GovCard interactive className="p-5 flex flex-col gap-3 animate-slide-up">
      <div className="flex items-start justify-between gap-3">
        <h3 className="font-semibold text-gov-text leading-snug line-clamp-2 text-sm">
          {scheme.scheme_name}
        </h3>
        {eligibilityStatus && (
          <span className="shrink-0 badge-blue">
            {t(`eligibility.status.${eligibilityStatus}`)}
          </span>
        )}
      </div>

      <div className="flex items-center gap-3 text-xs text-gov-muted flex-wrap">
        <span className="flex items-center gap-1">
          <MapPin size={11} />
          {scheme.state}
        </span>
        {deadline ? (
          <span className={`flex items-center gap-1 ${isUrgent ? 'text-gov-warning' : ''}`}>
            <Calendar size={11} />
            Deadline: {deadline.toLocaleDateString('en-IN')}
          </span>
        ) : (
          <span className="text-gov-success">Open-ended</span>
        )}
      </div>

      <p className="text-gov-muted text-xs leading-relaxed line-clamp-2">
        {scheme.description || scheme.benefits}
      </p>

      {explanation && (
        <p className="text-primary-600 text-xs italic line-clamp-2 bg-blue-50 p-2 rounded-card">
          {explanation}
        </p>
      )}

      <Link
        to={`/schemes/${scheme.scheme_id || scheme.id}`}
        className="mt-auto flex items-center gap-1 text-primary-600 hover:text-primary-700 text-xs font-semibold transition-colors group min-h-[32px]"
      >
        View Details <ArrowRight size={13} className="group-hover:translate-x-0.5 transition-transform" />
      </Link>
    </GovCard>
  )
}
