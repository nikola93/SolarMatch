import { z } from 'zod'
import { ROOF_TYPES } from '../../constants/roofTypes.ts'
import { STATE_CODES } from '../../constants/stateCodes.ts'

const WHOLE_DOLLARS = 'Enter a whole number of dollars.'

export const projectCreateSchema = z.object({
  street_address: z.string().trim().min(1, 'Enter the street address.').max(200, 'Use at most 200 characters.'),
  zip_code: z
    .string()
    .trim()
    .regex(/^[0-9]{5}$/, 'Enter a 5-digit ZIP code.'),
  state: z.enum(STATE_CODES, { errorMap: () => ({ message: 'Choose a state.' }) }),
  // The input holds text, so the value is converted to a number before the rules run.
  average_monthly_bill_usd: z.coerce
    .number({ invalid_type_error: WHOLE_DOLLARS })
    .int(WHOLE_DOLLARS)
    .positive('Enter an amount above $0.')
    .max(100_000, 'Enter at most $100,000.'),
  roof_type: z.enum(ROOF_TYPES, { errorMap: () => ({ message: 'Choose a roof type.' }) }),
  note: z.string().trim().max(2000, 'Use at most 2000 characters.'),
})
