import { z } from 'zod'
import type { RoofType, StateCode } from '../../client'
import { ROOF_TYPES } from '../../constants/roofTypes.ts'
import { STATE_CODES } from '../../constants/stateCodes.ts'

const WHOLE_DOLLARS = 'Enter a whole number of dollars.'

export const projectCreateSchema = z.object({
  street_address: z.string().trim().min(1, 'Enter the street address.').max(200, 'Use at most 200 characters.'),
  zip_code: z
    .string()
    .trim()
    .regex(/^[0-9]{5}$/, 'Enter a 5-digit ZIP code.'),
  state: z.enum(STATE_CODES, 'Choose a state.'),
  // The input holds text. It is converted to a number only once it is known not to be empty,
  // because an empty text would convert to 0.
  average_monthly_bill_usd: z
    .string()
    .trim()
    .min(1, 'Enter your average monthly bill.')
    .pipe(
      z.coerce
        .number<string>(WHOLE_DOLLARS)
        .int(WHOLE_DOLLARS)
        .positive('Enter an amount above $0.')
        .max(100_000, 'Enter at most $100,000.'),
    ),
  roof_type: z.enum(ROOF_TYPES, 'Choose a roof type.'),
  note: z.string().trim().max(2000, 'Use at most 2000 characters.'),
})

// What the form holds while it is being filled in: text, and '' while nothing is chosen.
export type ProjectCreateValues = {
  street_address: string
  zip_code: string
  state: StateCode | ''
  average_monthly_bill_usd: string
  roof_type: RoofType | ''
  note: string
}

export const emptyProjectCreate: ProjectCreateValues = {
  street_address: '',
  zip_code: '',
  state: '',
  average_monthly_bill_usd: '',
  roof_type: '',
  note: '',
}
