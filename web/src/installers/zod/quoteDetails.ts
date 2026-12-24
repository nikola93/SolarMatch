import { z } from 'zod'

const WHOLE_NUMBER = 'Enter a whole number.'

// A decimal stays a string from the input to the request, so it never passes through a float.
function decimal(wholeDigits: number, message: string) {
  const pattern = new RegExp(`^[0-9]{1,${wholeDigits}}(\\.[0-9]{1,2})?$`)
  return z
    .string()
    .trim()
    .regex(pattern, message)
    .refine((value) => !pattern.test(value) || Number(value) > 0, 'Enter a value above 0.')
}

// The input holds text. It is converted to a number only once it is known not to be empty,
// because an empty text would convert to 0, which is a valid warranty.
function wholeNumber(required: string, rules: z.ZodCoercedNumber<string>) {
  return z.string().trim().min(1, required).pipe(rules)
}

export const quoteDetailsSchema = z.object({
  system_size_kw: decimal(3, 'Enter the size in kW, such as 6.5.'),
  total_price_usd: decimal(8, 'Enter the price in dollars, such as 18500 or 18500.50.'),
  panel_manufacturer: z
    .string()
    .trim()
    .min(1, 'Enter the panel manufacturer.')
    .max(100, 'Use at most 100 characters.'),
  panel_count: wholeNumber(
    'Enter the number of panels.',
    z.coerce
      .number<string>(WHOLE_NUMBER)
      .int(WHOLE_NUMBER)
      .positive('Enter at least 1 panel.')
      .max(10_000, 'Enter at most 10,000 panels.'),
  ),
  warranty_years: wholeNumber(
    'Enter the warranty in years.',
    z.coerce
      .number<string>(WHOLE_NUMBER)
      .int(WHOLE_NUMBER)
      .min(0, WHOLE_NUMBER)
      .max(100, 'Enter at most 100 years.'),
  ),
  estimated_annual_production_kwh: wholeNumber(
    'Enter the estimated production in kWh.',
    z.coerce
      .number<string>(WHOLE_NUMBER)
      .int(WHOLE_NUMBER)
      .positive('Enter the estimated production in kWh.')
      .max(10_000_000, 'Enter at most 10,000,000 kWh.'),
  ),
  message: z.string().trim().max(2000, 'Use at most 2000 characters.'),
})

// What the form holds while it is being filled in: every field as the text that was typed.
export type QuoteDetailsValues = z.input<typeof quoteDetailsSchema>
// What comes out of the schema: trimmed text and real numbers.
export type QuoteDetails = z.output<typeof quoteDetailsSchema>

export const emptyQuoteDetails: QuoteDetailsValues = {
  system_size_kw: '',
  total_price_usd: '',
  panel_manufacturer: '',
  panel_count: '',
  warranty_years: '',
  estimated_annual_production_kwh: '',
  message: '',
}
