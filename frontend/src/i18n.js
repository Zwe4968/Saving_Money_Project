import { createI18n } from 'vue-i18n'
import en from './locales/en.json'
import my from './locales/my.json'
import th from './locales/th.json'
import zh from './locales/zh.json'

export const SUPPORTED_LOCALES = [
  { code: 'en', label: 'English' },
  { code: 'my', label: 'Myanmar' },
  { code: 'th', label: 'Thai' },
  { code: 'zh', label: 'Chinese' }
]

const savedLocale = localStorage.getItem('locale')
const defaultLocale = SUPPORTED_LOCALES.some(l => l.code === savedLocale) ? savedLocale : 'en'

const i18n = createI18n({
  legacy: false,
  locale: defaultLocale,
  fallbackLocale: 'en',
  messages: { en, my, th, zh }
})

export default i18n
