import type { RoofType } from '../client'

// Typed as a Record so a roof type added on the server fails the type check until it has a label here.
export const ROOF_TYPE_LABELS: Record<RoofType, string> = {
  asphalt_shingle: 'Asphalt shingle',
  metal: 'Metal',
  tile: 'Tile',
  flat: 'Flat',
}

export const ROOF_TYPES = Object.keys(ROOF_TYPE_LABELS) as [RoofType, ...RoofType[]]
