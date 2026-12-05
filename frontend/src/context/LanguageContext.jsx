import { createContext, useContext, useState, useEffect } from 'react'
import english from '../locales/en.json'
import hindi from '../locales/hi.json'
import telugu from '../locales/te.json'

const LanguageContext = createContext(null)

const LANGUAGES = [
  { code: 'en', label: 'English' },
  { code: 'hi', label: 'हिंदी' },
  { code: 'te', label: 'తెలుగు' },
]
const dictionaries = { en: english, hi: hindi, te: telugu }

export function LanguageProvider({ children }) {
  const [language, setLanguage] = useState(() => {
    const saved = localStorage.getItem('ss_lang')
    return dictionaries[saved] ? saved : 'en'
  })

  useEffect(() => {
    document.documentElement.lang = language
  }, [language])

  function changeLanguage(code) {
    if (!dictionaries[code]) return
    localStorage.setItem('ss_lang', code)
    setLanguage(code)
  }

  function t(key) {
    return dictionaries[language][key] || dictionaries.en[key] || key
  }

  return (
    <LanguageContext.Provider value={{ language, changeLanguage, languages: LANGUAGES, t }}>
      {children}
    </LanguageContext.Provider>
  )
}

export function useLanguage() {
  return useContext(LanguageContext)
}
