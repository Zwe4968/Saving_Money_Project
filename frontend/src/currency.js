import { ref } from 'vue'

export const SUPPORTED_CURRENCIES = [
  { code: 'USD', label: 'US Dollar ($)', symbol: '$' },
  { code: 'THB', label: 'Thai Baht (฿)', symbol: '฿' },
  { code: 'MMK', label: 'Myanmar Kyat (K)', symbol: 'K' }
]

const savedCurrency = localStorage.getItem('currency')
const defaultCurrency = SUPPORTED_CURRENCIES.some(c => c.code === savedCurrency) ? savedCurrency : 'USD'

export const currentCurrency = ref(defaultCurrency)

export function setCurrency(code) {
  currentCurrency.value = code
  localStorage.setItem('currency', code)
}

export function getCurrencySymbol() {
  const match = SUPPORTED_CURRENCIES.find(c => c.code === currentCurrency.value)
  return match ? match.symbol : '$'
}

export function formatCurrency(val) {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: currentCurrency.value,
    currencyDisplay: 'narrowSymbol',
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  }).format(val)
}

export function formatShortCurrency(val) {
  const symbol = getCurrencySymbol()
  if (val >= 1000000) {
    return symbol + (val / 1000000).toFixed(1) + 'M'
  } else if (val >= 1000) {
    return symbol + (val / 1000).toFixed(1) + 'K'
  }
  return formatCurrency(val)
}
