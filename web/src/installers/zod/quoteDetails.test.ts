import { describe, expect, it } from 'vitest'
import { quoteDetailsSchema, type QuoteDetailsValues } from './quoteDetails'

// A filled-in quote form that passes every rule. Each test changes one field of it.
const valid: QuoteDetailsValues = {
  system_size_kw: '7.5',
  total_price_usd: '21000.10',
  panel_manufacturer: 'SunPower',
  panel_count: '20',
  warranty_years: '25',
  estimated_annual_production_kwh: '10400',
  message: '',
}

describe('quoteDetailsSchema', () => {
  it('keeps a price as the text that was typed', () => {
    const quote = quoteDetailsSchema.parse(valid)

    // As a number this would be 21000.1. The zero at the end shows the price never became a float.
    expect(quote.total_price_usd).toBe('21000.10')
  })

  it('accepts a warranty of 0 years but refuses an empty one', () => {
    const zeroYears = quoteDetailsSchema.safeParse({ ...valid, warranty_years: '0' })
    const leftEmpty = quoteDetailsSchema.safeParse({ ...valid, warranty_years: '' })

    expect(zeroYears.data?.warranty_years).toBe(0)
    // Converting '' to a number gives 0 as well, so an empty field must be caught before that.
    expect(leftEmpty.error?.issues[0].message).toBe('Enter the warranty in years.')
  })
})
