import type { QuoteSort } from '../client'

export const QUOTE_SORT_LABELS: Record<QuoteSort, string> = {
  total_price: 'Total price, lowest first',
  price_per_watt: 'Price per watt, lowest first',
  warranty: 'Warranty, longest first',
}
