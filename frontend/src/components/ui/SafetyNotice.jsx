import { AlertTriangle } from 'lucide-react'
import { useLanguage } from '../../context/LanguageContext'

export default function SafetyNotice() {
  const { t } = useLanguage()

  return (
    <aside className="flex items-start gap-2 rounded-card border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900" role="note">
      <AlertTriangle size={18} className="mt-0.5 shrink-0" aria-hidden="true" />
      <p>{t('common.disclaimer')}</p>
    </aside>
  )
}
