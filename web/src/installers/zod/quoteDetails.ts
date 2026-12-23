import { z } from 'zod'

const WHOLE_NUMBER = 'Enter a whole number.'
const WHOLE_YEARS = 'Enter the warranty as a whole number of years.'

// A decimal stays a string from the input to the request, so it never passes through a float.
function decimal(wholeDigits: number, message: string) {
  const pattern = new RegExp(`^[0-9]{1,${wholeDigits}}(\\.[0-9]{1,2})?$`)
  return z
    .string()
    .trim()
    .regex(pattern, message)
    .refine((value) => !pattern.test(value) || Number(value) > 0, 'Enter a value above 0.')
}

export const quoteDetailsSchema = z.object({
  system_size_kw: decimal(3, 'Enter the size in kW, such as 6.5.'),
  total_price_usd: decimal(8, 'Enter the price in dollars, such as 18500 or 18500.50.'),
  panel_manufacturer: z
    .string()
    .trim()
    .min(1, 'Enter the panel manufacturer.')
    .max(100, 'Use at most 100 characters.'),
  panel_count: z.coerce
    .number({ invalid_type_error: WHOLE_NUMBER })
    .int(WHOLE_NUMBER)
    .positive('Enter at least 1 panel.')
    .max(10_000, 'Enter at most 10,000 panels.'),
  // 0 years is allowed, so an empty input must not be coerced to 0. As undefined it fails as not a number.
  warranty_years: z.preprocess(
    (value) => (typeof value === 'string' && value.trim() === '' ? undefined : value),
    z.coerce
      .number({ invalid_type_error: WHOLE_YEARS })
      .int(WHOLE_YEARS)
      .min(0, WHOLE_YEARS)
      .max(100, 'Enter at most 100 years.'),
  ),
  estimated_annual_production_kwh: z.coerce
    .number({ invalid_type_error: WHOLE_NUMBER })
    .int(WHOLE_NUMBER)
    .positive('Enter the estimated production in kWh.')
    .max(10_000_000, 'Enter at most 10,000,000 kWh.'),
  message: z.string().trim().max(2000, 'Use at most 2000 characters.'),
})
