const usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })
const wholeUsd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 })
const number = new Intl.NumberFormat('en-US')
const date = new Intl.DateTimeFormat('en-US', { dateStyle: 'medium' })

// Decimal amounts arrive as strings ("18500.00"). Turning one into a float is fine for display only.
export const formatUsd = (amount: string) => usd.format(Number(amount))
export const formatWholeUsd = (amount: number) => wholeUsd.format(amount)
export const formatNumber = (value: number) => number.format(value)
export const formatYears = (years: number) => (years === 1 ? '1 year' : `${years} years`)
export const formatDate = (iso: string) => date.format(new Date(iso))
